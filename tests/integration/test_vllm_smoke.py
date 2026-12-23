import pytest

from inference_bench.backends.vllm_backend import VllmBackend

pytestmark = pytest.mark.integration


def test_vllm_requires_cuda_and_explicit_start() -> None:
    caps = VllmBackend().capabilities()
    if not caps.available:
        pytest.skip(f"vLLM unavailable: {caps.reason}")
    pytest.skip("vLLM serving is a separate experiment and is not started automatically")
