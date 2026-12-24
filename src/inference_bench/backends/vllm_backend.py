"""Optional vLLM serving adapter. This path is never mixed with single-request Transformers."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from inference_bench.backends.base import BackendCapabilities
from inference_bench.errors import BackendUnavailableError
from inference_bench.memory_monitor import host_memory_snapshot
from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent


class VllmBackend:
    name = "vllm"

    def __init__(self) -> None:
        self._engine: Any = None

    def capabilities(self) -> BackendCapabilities:
        try:
            import vllm  # noqa: F401
        except ImportError as exc:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason=f"vLLM is not installed: {exc}",
                device_label="cuda-serving",
            )
        try:
            import torch
        except ImportError:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason="PyTorch is required to verify CUDA before vLLM serving",
                device_label="cuda-serving",
            )
        hip = getattr(getattr(torch, "version", None), "hip", None)
        if hip:
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason="vLLM serving in this project is reserved for a verified NVIDIA CUDA host",
                device_label="cuda-serving",
            )
        if not torch.cuda.is_available():
            return BackendCapabilities(
                name=self.name,
                available=False,
                reason="vLLM serving requires a verified CUDA device",
                device_label="cuda-serving",
            )
        return BackendCapabilities(
            name=self.name,
            available=True,
            reason="vLLM and CUDA are available; server start remains explicit",
            device_label="cuda-serving",
        )

    def load(self, model: ModelSpec) -> LoadResult:
        caps = self.capabilities()
        if not caps.available:
            raise BackendUnavailableError(caps.reason)
        raise BackendUnavailableError(
            "vLLM serving is implemented as a separate experiment and is not started automatically. "
            "Start a compatible NVIDIA host and an explicit serving command before claiming results."
        )

    def unload(self) -> None:
        self._engine = None

    def reset_measurement_stats(self) -> None:
        return None

    def encode_token_ids(self, text: str) -> list[int]:
        raise BackendUnavailableError("vLLM backend is not loaded")

    def render_chat(self, messages: list[dict[str, str]], enable_thinking: bool) -> str:
        raise BackendUnavailableError("vLLM backend is not loaded")

    def count_tokens(self, text: str) -> int:
        raise BackendUnavailableError("vLLM backend is not loaded")

    def count_output_tokens(self, text: str) -> int:
        raise BackendUnavailableError("vLLM backend is not loaded")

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
        raise BackendUnavailableError("vLLM backend is not loaded")
        yield StreamEvent()  # pragma: no cover

    def runtime_metadata(self) -> dict[str, str | None]:
        from inference_bench.environment import package_version

        return {"vllm": package_version("vllm")}

    def memory_snapshot(self) -> MemorySnapshot:
        return host_memory_snapshot()
