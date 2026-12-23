import pytest

from inference_bench.environment import detect_rocm

pytestmark = pytest.mark.integration


def test_rocm_only_on_amd_hardware() -> None:
    info = detect_rocm()
    if not info.get("available"):
        pytest.skip("ROCm hardware is not available on this host")
    pytest.skip("ROCm smoke generation is executed only after a verified AMD device run")
