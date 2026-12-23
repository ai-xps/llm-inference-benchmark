from inference_bench.timing import cuda_synchronize


class UnavailableCuda:
    def is_available(self) -> bool:
        return False

    def synchronize(self) -> None:
        raise AssertionError("synchronize must not run when CUDA is unavailable")


class TorchNoCuda:
    cuda = UnavailableCuda()


def test_cuda_sync_skipped_when_unavailable() -> None:
    cuda_synchronize(TorchNoCuda())


def test_cuda_sync_skipped_when_torch_missing_cuda_attr() -> None:
    class Torch:
        pass

    cuda_synchronize(Torch())
