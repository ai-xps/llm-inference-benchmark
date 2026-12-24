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


class FakeHipTorch:
    version = HipVersion()
    cuda = FakeCudaApi()


def test_cuda_backend_refuses_hip_host(monkeypatch) -> None:
    import torch

    monkeypatch.setattr(torch, "version", HipVersion(), raising=False)
    caps = TransformersBackend(device_preference="cuda").capabilities()
    assert caps.available is False
    assert "rocm" in caps.reason.lower() or "hip" in caps.reason.lower()


def test_detect_cuda_does_not_label_hip_as_nvidia(monkeypatch) -> None:
    import torch

    monkeypatch.setattr(torch.version, "hip", "6.2", raising=False)
    info = detect_cuda()
    assert info["hip_version"] == "6.2"
    assert info["cuda_available"] is False


def test_rocm_memory_label_is_not_nvidia_vram() -> None:
    label = memory_metric_label("rocm")
    assert "ROCm" in label
    assert "CUDA allocated" not in label
    assert "VRAM" not in label
