"""CPU-only Transformers path. Results are labelled CPU, never GPU."""

from __future__ import annotations

from inference_bench.backends.transformers_backend import TransformersBackend


class CpuBackend(TransformersBackend):
    name = "cpu"

    def __init__(self) -> None:
        super().__init__(device_preference="cpu")

    def capabilities(self):
        caps = super().capabilities()
        import platform

        arch = platform.machine()
        reason = caps.reason
        if caps.available:
            reason = (
                f"CPU Transformers path is available on {arch}. "
                "This is not x86_64 evidence unless the host architecture is x86_64."
            )
        return type(caps)(
            name=self.name,
            available=caps.available,
            reason=reason,
            device_label="cpu",
        )
