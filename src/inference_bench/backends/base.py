"""Shared backend contract. Apple and CUDA logic stay inside adapters."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Protocol

from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent


class BackendCapabilities:
    def __init__(
        self,
        *,
        name: str,
        available: bool,
        reason: str,
        device_label: str,
    ) -> None:
        self.name = name
        self.available = available
        self.reason = reason
        self.device_label = device_label


class Backend(Protocol):
    name: str

    def capabilities(self) -> BackendCapabilities: ...

    def load(self, model: ModelSpec) -> LoadResult: ...

    def unload(self) -> None: ...

    def render_chat(self, messages: list[dict[str, str]], enable_thinking: bool) -> str: ...

    def count_tokens(self, text: str) -> int: ...

    def count_output_tokens(self, text: str) -> int: ...

    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
        timeout_s: float | None = None,
    ) -> Iterator[StreamEvent]: ...

    def runtime_metadata(self) -> dict[str, str | None]: ...

    def memory_snapshot(self) -> MemorySnapshot: ...

    def reset_measurement_stats(self) -> None: ...

    def encode_token_ids(self, text: str) -> list[int]: ...
