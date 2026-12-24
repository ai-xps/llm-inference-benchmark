"""Hugging Face Transformers adapter with CUDA/ROCm-aware timing."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from threading import Thread
from typing import Any

from inference_bench.backends.base import BackendCapabilities
from inference_bench.backends.chat import apply_chat_template, directory_size_bytes
from inference_bench.errors import BackendUnavailableError, ConfigError, WeightsMissingError
from inference_bench.memory_monitor import host_memory_snapshot, merge_snapshots
from inference_bench.quantisation import require_cuda_quantisation
from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent
from inference_bench.timing import cuda_synchronize, now_ns, ns_to_ms
from inference_bench.token_events import TokenEventQueue


class TransformersBackend:
    name = "transformers"

    def __init__(self, device_preference: str = "cuda") -> None:
        self.device_preference = device_preference
        self._model: Any = None
        self._tokenizer: Any = None
        self._torch: Any = None
        self._device: str | None = None
        self._loaded: ModelSpec | None = None
        self._request_timeout_s = 300.0

    def capabilities(self) -> BackendCapabilities:
        try:
            import torch
            import transformers  # noqa: F401
        except ImportError as exc:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason=f"PyTorch or Transformers is not installed: {exc}",
                device_label=self.device_preference,
            )
        hip = getattr(getattr(torch, "version", None), "hip", None)
        cuda_visible = bool(getattr(torch, "cuda", None) and torch.cuda.is_available())
        if self.device_preference == "cuda":
            if hip:
                return BackendCapabilities(
                    name=self.name,
                    available=False,
                    reason="PyTorch HIP/ROCm is present; use backend rocm rather than labelling this NVIDIA CUDA",
                    device_label="cuda",
                )
            if not cuda_visible:
                return BackendCapabilities(
                    name=self.name,
                    available=False,
                    reason="torch.cuda.is_available() is false; CUDA is not reported from import alone",
                    device_label="cuda",
                )
            device_name = torch.cuda.get_device_name(0)
            return BackendCapabilities(
                name=self.name,
                available=True,
                reason=f"CUDA device detected: {device_name}",
                device_label="cuda",
            )
        if self.device_preference == "rocm":
            if not hip:
                return BackendCapabilities(
                    name=self.name,
                    available=False,
                    reason="torch.version.hip is missing; ROCm is not reported from CUDA APIs alone",
                    device_label="rocm",
                )
            if not cuda_visible:
                return BackendCapabilities(
                    name=self.name,
                    available=False,
                    reason="HIP is present but no ROCm device is visible",
                    device_label="rocm",
                )
            device_name = torch.cuda.get_device_name(0)
            return BackendCapabilities(
                name=self.name,
                available=True,
                reason=f"ROCm/HIP device detected: {device_name}",
                device_label="rocm",
            )
        return BackendCapabilities(
            name=self.name,
            available=True,
            reason="CPU Transformers path is available",
            device_label="cpu",
        )

    def load(self, model: ModelSpec) -> LoadResult:
        caps = self.capabilities()
        if not caps.available:
            raise BackendUnavailableError(caps.reason)
        path = Path(model.local_path)
        source = str(path) if path.exists() else None
        if source is None:
            raise WeightsMissingError(
                f"weights not found at {model.local_path}. Run inference-bench prepare-models first."
            )
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        accelerator = self.device_preference in {"cuda", "rocm"}
        self._device = "cuda" if accelerator else "cpu"
        start = now_ns()
        tokenizer = AutoTokenizer.from_pretrained(source, local_files_only=True)
        dtype = torch.bfloat16 if model.compute_dtype == "bfloat16" else torch.float16
        load_kwargs: dict[str, Any] = {
            "local_files_only": True,
            "torch_dtype": dtype,
        }
        if accelerator:
            load_kwargs["device_map"] = "cuda"
            quant = require_cuda_quantisation(model)
            if quant is not None:
                load_kwargs["quantization_config"] = _bitsandbytes_config(quant, torch)
        elif not _cpu_unquantised(model):
            raise ConfigError("CPU Transformers runs in this benchmark use unquantised BF16 weights")
        loaded = AutoModelForCausalLM.from_pretrained(source, **load_kwargs)
        if self._device == "cpu":
            loaded = loaded.to("cpu")
        loaded.eval()
        if accelerator:
            cuda_synchronize(torch)
        elapsed = ns_to_ms(now_ns() - start)
        self._model = loaded
        self._tokenizer = tokenizer
        self._loaded = model
        self.reset_measurement_stats()
        return LoadResult(
            load_time_ms=elapsed,
            model_size_bytes=directory_size_bytes(source),
            tokenizer_id=model.tokenizer_id or model.model_id,
        )

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        self._loaded = None
        if self._torch is not None and self._device == "cuda":
            self._torch.cuda.empty_cache()
            cuda_synchronize(self._torch)

    def render_chat(self, messages: list[dict[str, str]], enable_thinking: bool) -> str:
        self._require_loaded()
        return apply_chat_template(self._tokenizer, messages, enable_thinking)

    def count_tokens(self, text: str) -> int:
        return len(self.encode_token_ids(text))

    def encode_token_ids(self, text: str) -> list[int]:
        self._require_loaded()
        encoded = self._tokenizer.encode(text, add_special_tokens=False)
        if hasattr(encoded, "tolist"):
            encoded = encoded.tolist()
        return [int(token_id) for token_id in encoded]

    def count_output_tokens(self, text: str) -> int:
        return self.count_tokens(text)

    def reset_measurement_stats(self) -> None:
        torch = self._torch
        if torch is None or self._device != "cuda":
            return
        cuda_synchronize(torch)
        reset = getattr(torch.cuda, "reset_peak_memory_stats", None)
        if callable(reset):
            reset()

    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
        timeout_s: float | None = None,
    ) -> Iterator[StreamEvent]:
        self._require_loaded()
        torch = self._torch
        from transformers.generation.streamers import BaseStreamer

        timeout = timeout_s if timeout_s is not None else self._request_timeout_s
        torch.manual_seed(seed)
        if self._device == "cuda":
            torch.cuda.manual_seed_all(seed)
        inputs = self._tokenizer(prompt, return_tensors="pt")
        if self._device == "cuda":
            inputs = {key: value.to("cuda") for key, value in inputs.items()}

        events = TokenEventQueue(timeout_s=timeout, skip_prompt=True)

        class _Streamer(BaseStreamer):
            def put(self, value: Any) -> None:
                events.put(value)

            def end(self) -> None:
                events.end()

        generate_kwargs: dict[str, Any] = {
            **inputs,
            "max_new_tokens": max_tokens,
            "do_sample": temperature > 0,
            "streamer": _Streamer(),
        }
        if temperature > 0:
            generate_kwargs["temperature"] = temperature
        if self._tokenizer.pad_token_id is None and self._tokenizer.eos_token_id is not None:
            generate_kwargs["pad_token_id"] = self._tokenizer.eos_token_id

        errors: list[BaseException] = []

        def _worker() -> None:
            try:
                self._model.generate(**generate_kwargs)
            except BaseException as exc:  # noqa: BLE001 - generation thread errors must surface
                errors.append(exc)
                events.end()

        if self._device == "cuda":
            cuda_synchronize(torch)
        thread = Thread(target=_worker, daemon=True)
        thread.start()
        try:
            for token_id in events:
                text = self._tokenizer.decode([token_id], skip_special_tokens=True)
                yield StreamEvent(
                    text=text,
                    token_id=token_id,
                    event_kind="token",
                    is_final=False,
                )
        finally:
            thread.join(timeout=timeout)
        if thread.is_alive():
            raise TimeoutError(f"generation thread did not finish within {timeout} seconds")
        if errors:
            raise errors[0]
        if self._device == "cuda":
            cuda_synchronize(torch)
        yield StreamEvent(text="", is_final=True, finish_reason="stop", event_kind="final")

    def runtime_metadata(self) -> dict[str, str | None]:
        from inference_bench.environment import package_version

        return {
            "torch": package_version("torch"),
            "transformers": package_version("transformers"),
            "bitsandbytes": package_version("bitsandbytes"),
            "device": self._device,
            "device_preference": self.device_preference,
            "hip": _hip_version(self._torch),
        }

    def memory_snapshot(self) -> MemorySnapshot:
        host = host_memory_snapshot()
        backend = MemorySnapshot()
        torch = self._torch
        if torch is not None and self._device == "cuda" and torch.cuda.is_available():
            free_bytes, total_bytes = torch.cuda.mem_get_info()
            backend.accelerator_name = torch.cuda.get_device_name(0)
            backend.accelerator_memory_total_bytes = int(total_bytes)
            backend.accelerator_memory_free_bytes = int(free_bytes)
            backend.backend_memory_active_bytes = int(torch.cuda.memory_allocated())
            backend.backend_memory_cache_bytes = int(torch.cuda.memory_reserved())
            backend.backend_memory_peak_bytes = int(torch.cuda.max_memory_allocated())
        elif self._device == "cpu":
            backend.accelerator_name = "cpu"
        return merge_snapshots(host, backend)

    def _require_loaded(self) -> None:
        if self._model is None or self._tokenizer is None:
            raise RuntimeError("Transformers model is not loaded")


def _cpu_unquantised(model: ModelSpec) -> bool:
    method = (model.quant_method or "none").lower()
    return method in {"none", "bf16", "bfloat16"} or model.quant_bits in {None, 16}


def _bitsandbytes_config(quant: dict[str, Any], torch_module: Any) -> Any:
    try:
        import bitsandbytes  # noqa: F401
        from transformers import BitsAndBytesConfig
    except ImportError as exc:
        raise BackendUnavailableError(
            "bitsandbytes is required for 8-bit and 4-bit CUDA/ROCm loads"
        ) from exc
    kwargs = dict(quant)
    compute = kwargs.pop("bnb_4bit_compute_dtype", None)
    if compute == "bfloat16":
        kwargs["bnb_4bit_compute_dtype"] = torch_module.bfloat16
    elif compute == "float16":
        kwargs["bnb_4bit_compute_dtype"] = torch_module.float16
    return BitsAndBytesConfig(**kwargs)


def _hip_version(torch_module: Any) -> str | None:
    if torch_module is None:
        return None
    hip = getattr(getattr(torch_module, "version", None), "hip", None)
    return str(hip) if hip else None
