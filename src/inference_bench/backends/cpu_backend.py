"""CPU-only Transformers path. Results are labelled CPU, never GPU."""

from __future__ import annotations

from inference_bench.backends.transformers_backend import TransformersBackend


class CpuBackend(TransformersBackend):
    name = "cpu"

    def __init__(self) -> None:
        super().__init__(device_preference="cpu")
