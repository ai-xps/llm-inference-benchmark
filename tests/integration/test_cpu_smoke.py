from pathlib import Path

import pytest

from inference_bench.backends.cpu_backend import CpuBackend

pytestmark = pytest.mark.integration


def test_cpu_backend_or_skip() -> None:
    caps = CpuBackend().capabilities()
    if not caps.available:
        pytest.skip(f"CPU Transformers unavailable: {caps.reason}")
    weights = Path("models/Qwen2.5-1.5B-Instruct")
    if not weights.exists():
        pytest.skip("CPU smoke weights missing; run inference-bench prepare-models --profile smoke")
    pytest.skip("CPU smoke is labelled separately and is not part of the Apple MLX working gate")
