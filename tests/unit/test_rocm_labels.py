import sys
from types import ModuleType, SimpleNamespace

from inference_bench.backends.transformers_backend import TransformersBackend
from inference_bench.comparison import memory_metric_label
from inference_bench.environment import detect_cuda


class HipVersion:
    hip = "6.2"
    cuda = None


class FakeCudaApi:
    def is_available(self) -> bool:
        return True

    def get_device_name(self, index: int) -> str:
        return "AMD fake"


def _install_fake_hip_torch(monkeypatch) -> ModuleType:
    """Provide a HIP-labelled torch even when the CI extra does not install PyTorch."""

    fake_torch = ModuleType("torch")
    fake_torch.version = HipVersion()
    fake_torch.cuda = FakeCudaApi()
    fake_torch.__version__ = "0.0-fake"
    fake_transformers = ModuleType("transformers")
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "transformers", fake_transformers)
    return fake_torch


def test_cuda_backend_refuses_hip_host(monkeypatch) -> None:
    _install_fake_hip_torch(monkeypatch)
    caps = TransformersBackend(device_preference="cuda").capabilities()
    assert caps.available is False
    assert "rocm" in caps.reason.lower() or "hip" in caps.reason.lower()


def test_detect_cuda_does_not_label_hip_as_nvidia(monkeypatch) -> None:
    fake_torch = _install_fake_hip_torch(monkeypatch)
    fake_torch.version = SimpleNamespace(hip="6.2", cuda=None)
    info = detect_cuda()
    assert info["hip_version"] == "6.2"
    assert info["cuda_available"] is False


def test_rocm_memory_label_is_not_nvidia_vram() -> None:
    label = memory_metric_label("rocm")
    assert "ROCm" in label
    assert "CUDA allocated" not in label
    assert "VRAM" not in label
