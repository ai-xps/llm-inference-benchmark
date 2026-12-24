"""ROCm Transformers path. PyTorch may expose HIP through torch.cuda; labels stay ROCm."""

from __future__ import annotations

from inference_bench.backends.transformers_backend import TransformersBackend


class RocmBackend(TransformersBackend):
    name = "rocm"

    def __init__(self) -> None:
        super().__init__(device_preference="rocm")
