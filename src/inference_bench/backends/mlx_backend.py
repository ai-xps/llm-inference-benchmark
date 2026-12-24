"""Apple Silicon MLX-LM adapter. Unified memory is never labelled as VRAM."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from inference_bench.backends.base import BackendCapabilities
from inference_bench.backends.chat import apply_chat_template, directory_size_bytes
from inference_bench.errors import BackendUnavailableError, WeightsMissingError
from inference_bench.memory_monitor import host_memory_snapshot, merge_snapshots
from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent
from inference_bench.timing import mlx_synchronize, now_ns, ns_to_ms


class MlxBackend:
    name = "mlx"

    def __init__(self) -> None:
        self._model: Any = None
        self._tokenizer: Any = None
        self._mx: Any = None
        self._loaded_path: str | None = None

    def capabilities(self) -> BackendCapabilities:
        try:
            import mlx.core as mx
            import mlx_lm  # noqa: F401
        except ImportError as exc:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason=f"MLX or MLX-LM is not installed: {exc}",
                device_label="apple-unified-memory",
            )
        metal = getattr(mx, "metal", None)
        metal_ok = bool(metal and callable(getattr(metal, "is_available", None)) and metal.is_available())
        if not metal_ok:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason="Metal is not available on this host",
                device_label="apple-unified-memory",
            )
        return BackendCapabilities(
            name=self.name,
            available=True,
            reason="MLX and Metal are available",
            device_label="apple-unified-memory",
        )

    def load(self, model: ModelSpec) -> LoadResult:
        caps = self.capabilities()
        if not caps.available:
            raise BackendUnavailableError(caps.reason)
        path = Path(model.local_path)
        if not path.exists():
            raise WeightsMissingError(
                f"MLX weights not found at {path}. Run: inference-bench prepare-models --profile ..."
            )
        import mlx.core as mx
        from mlx_lm import load

        self._mx = mx
        start = now_ns()
        loaded_model, tokenizer = load(str(path))
        mlx_synchronize(mx)
        elapsed = ns_to_ms(now_ns() - start)
        self._model = loaded_model
        self._tokenizer = tokenizer
        self._loaded_path = str(path)
        self.reset_measurement_stats()
        return LoadResult(
            load_time_ms=elapsed,
            model_size_bytes=directory_size_bytes(str(path)),
            tokenizer_id=model.tokenizer_id or model.model_id,
        )

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        self._loaded_path = None
        if self._mx is not None and hasattr(self._mx, "clear_cache"):
            self._mx.clear_cache()
            mlx_synchronize(self._mx)

    def render_chat(self, messages: list[dict[str, str]], enable_thinking: bool) -> str:
        self._require_loaded()
        return apply_chat_template(self._tokenizer, messages, enable_thinking)

    def count_tokens(self, text: str) -> int:
        return len(self.encode_token_ids(text))

    def encode_token_ids(self, text: str) -> list[int]:
        self._require_loaded()
        encoded = self._tokenizer.encode(text)
        if hasattr(encoded, "tolist"):
            encoded = encoded.tolist()
        return [int(token_id) for token_id in encoded]

    def reset_measurement_stats(self) -> None:
        mx = self._mx
        if mx is not None and hasattr(mx, "reset_peak_memory"):
            mx.reset_peak_memory()

    def count_output_tokens(self, text: str) -> int:
        return self.count_tokens(text)

    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
        timeout_s: float | None = None,
    ) -> Iterator[StreamEvent]:
        del timeout_s
        self._require_loaded()
        mx = self._mx
        if hasattr(mx, "random"):
            mx.random.seed(seed)
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler

        sampler = make_sampler(temp=temperature)
        mlx_synchronize(mx)
        for response in stream_generate(
            self._model,
            self._tokenizer,
            prompt,
            max_tokens=max_tokens,
            sampler=sampler,
        ):
            token_id = getattr(response, "token", None)
            yield StreamEvent(
                text=getattr(response, "text", "") or "",
                token_id=token_id,
                event_kind="token" if token_id is not None else "chunk",
                is_final=getattr(response, "finish_reason", None) is not None,
                finish_reason=getattr(response, "finish_reason", None),
                runtime_prompt_tokens=_optional_int(getattr(response, "prompt_tokens", None)),
                runtime_prompt_tps=_optional_float(getattr(response, "prompt_tps", None)),
                runtime_generation_tokens=_optional_int(getattr(response, "generation_tokens", None)),
                runtime_generation_tps=_optional_float(getattr(response, "generation_tps", None)),
                runtime_peak_memory_gb=_optional_float(getattr(response, "peak_memory", None)),
            )
        mlx_synchronize(mx)

    def runtime_metadata(self) -> dict[str, str | None]:
        from inference_bench.environment import package_version

        return {
            "mlx": package_version("mlx"),
            "mlx-lm": package_version("mlx-lm"),
            "transformers": package_version("transformers"),
        }

    def memory_snapshot(self) -> MemorySnapshot:
        host = host_memory_snapshot()
        backend = MemorySnapshot(accelerator_name="apple-gpu-unified-memory")
        if self._mx is not None:
            mx = self._mx
            backend.backend_memory_active_bytes = _call_int(mx, "get_active_memory")
            backend.backend_memory_cache_bytes = _call_int(mx, "get_cache_memory")
            backend.backend_memory_peak_bytes = _call_int(mx, "get_peak_memory")
        return merge_snapshots(host, backend)

    def _require_loaded(self) -> None:
        if self._model is None or self._tokenizer is None:
            raise RuntimeError("MLX model is not loaded")


def _call_int(module: Any, name: str) -> int | None:
    fn = getattr(module, name, None)
    if not callable(fn):
        return None
    value = fn()
    return int(value) if value is not None else None


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    return float(value)
