import platform
from pathlib import Path

import pytest

from inference_bench.backends.cpu_backend import CpuBackend

pytestmark = pytest.mark.integration


def test_cpu_backend_or_skip() -> None:
    caps = CpuBackend().capabilities()
    if not caps.available:
        pytest.skip(f"CPU Transformers unavailable: {caps.reason}")
    arch = platform.machine()
    if arch not in {"x86_64", "amd64"}:
        pytest.skip(
            f"x86_64 CPU baseline requires an x86_64 host; this architecture is {arch} and is not substituted"
        )
    weights = Path("models/Qwen2.5-1.5B-Instruct")
    if not weights.exists():
        pytest.skip("CPU smoke weights missing; run inference-bench prepare-models --profile smoke")
    pytest.skip("CPU generation smoke is executed only through scripts/run_cpu_x86.sh on a verified x86_64 host")
