"""Hugging Face Transformers adapter with CUDA-aware timing."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from threading import Thread
from typing import Any

from inference_bench.backends.base import BackendCapabilities
from inference_bench.backends.chat import apply_chat_template, directory_size_bytes
from inference_bench.errors import BackendUnavailableError, WeightsMissingError
from inference_bench.memory_monitor import host_memory_snapshot, merge_snapshots
from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent
from inference_bench.timing import cuda_synchronize, now_ns, ns_to_ms


class TransformersBackend:
    name = "transformers"

    def __init__(self, device_preference: str = "cuda") -> None:
        self.device_preference = device_preference
        self._model: Any = None
        self._tokenizer: Any = None
        self._torch: Any = None
        self._device: str | None = None
        self._loaded: ModelSpec | None = None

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
        if self.device_preference == "cuda":
            if not torch.cuda.is_available():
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
        self._device = "cuda" if self.device_preference == "cuda" else "cpu"
        start = now_ns()
        tokenizer = AutoTokenizer.from_pretrained(source, local_files_only=True)
        dtype = torch.bfloat16 if model.compute_dtype == "bfloat16" else torch.float16
        load_kwargs: dict[str, Any] = {
            "local_files_only": True,
            "torch_dtype": dtype,
        }
        if self._device == "cuda":
            load_kwargs["device_map"] = "cuda"
            if model.quant_bits == 8:
                load_kwargs["load_in_8bit"] = True
            elif model.quant_bits == 4:
                load_kwargs["load_in_4bit"] = True
        loaded = AutoModelForCausalLM.from_pretrained(source, **load_kwargs)
        if self._device == "cpu":
            loaded = loaded.to("cpu")
        loaded.eval()
        cuda_synchronize(torch)
        elapsed = ns_to_ms(now_ns() - start)
        self._model = loaded
        self._tokenizer = tokenizer
        self._loaded = model
        if self._device == "cuda":
            torch.cuda.reset_peak_memory_stats()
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
        self._require_loaded()
        return len(self._tokenizer.encode(text, add_special_tokens=False))

    def count_output_tokens(self, text: str) -> int:
        return self.count_tokens(text)

    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
    ) -> Iterator[StreamEvent]:
        self._require_loaded()
        torch = self._torch
        from transformers import TextIteratorStreamer

        torch.manual_seed(seed)
        if self._device == "cuda":
            torch.cuda.manual_seed_all(seed)
        inputs = self._tokenizer(prompt, return_tensors="pt")
        if self._device == "cuda":
            inputs = {key: value.to("cuda") for key, value in inputs.items()}
        streamer = TextIteratorStreamer(
            self._tokenizer,
            skip_prompt=True,
            skip_special_tokens=True,
        )
        generate_kwargs: dict[str, Any] = {
            **inputs,
            "max_new_tokens": max_tokens,
            "do_sample": temperature > 0,
            "streamer": streamer,
        }
        if temperature > 0:
            generate_kwargs["temperature"] = temperature
        cuda_synchronize(torch)
        thread = Thread(target=self._model.generate, kwargs=generate_kwargs, daemon=True)
        thread.start()
        pieces: list[str] = []
        for text in streamer:
            pieces.append(text)
            token_ids = self._tokenizer.encode(text, add_special_tokens=False)
            yield StreamEvent(
                text=text,
                token_id=token_ids[0] if token_ids else None,
                is_final=False,
            )
        thread.join()
        cuda_synchronize(torch)
        yield StreamEvent(text="", is_final=True, finish_reason="stop")

    def runtime_metadata(self) -> dict[str, str | None]:
        from inference_bench.environment import package_version

        return {
            "torch": package_version("torch"),
            "transformers": package_version("transformers"),
            "device": self._device,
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
