from inference_bench.backends.transformers_backend import TransformersBackend


class FakeCuda:
    def __init__(self) -> None:
        self.resets = 0
        self.syncs = 0

    def is_available(self) -> bool:
        return True

    def synchronize(self) -> None:
        self.syncs += 1

    def reset_peak_memory_stats(self) -> None:
        self.resets += 1


class FakeTorch:
    def __init__(self) -> None:
        self.cuda = FakeCuda()


def test_cuda_peak_reset_runs_per_request() -> None:
    backend = TransformersBackend(device_preference="cuda")
    backend._torch = FakeTorch()
    backend._device = "cuda"
    backend.reset_measurement_stats()
    backend.reset_measurement_stats()
    assert backend._torch.cuda.resets == 2
    assert backend._torch.cuda.syncs == 2


def test_cpu_reset_does_not_touch_cuda() -> None:
    backend = TransformersBackend(device_preference="cpu")
    backend._torch = FakeTorch()
    backend._device = "cpu"
    backend.reset_measurement_stats()
    assert backend._torch.cuda.resets == 0
