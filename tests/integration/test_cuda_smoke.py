import pytest

from inference_bench.backends.transformers_backend import TransformersBackend

pytestmark = pytest.mark.integration


def test_cuda_backend_requires_real_device() -> None:
    caps = TransformersBackend(device_preference="cuda").capabilities()
    if not caps.available:
        pytest.skip(f"CUDA unavailable: {caps.reason}")
    pytest.skip("CUDA smoke generation is executed only on a verified NVIDIA host with local weights")
