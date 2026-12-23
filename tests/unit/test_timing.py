from inference_bench.timing import cuda_synchronize, mlx_synchronize, now_ns, ns_to_ms, timed_ms


class FakeCuda:
    def __init__(self) -> None:
        self.calls = 0

    def is_available(self) -> bool:
        return True

    def synchronize(self) -> None:
        self.calls += 1


class FakeTorch:
    def __init__(self) -> None:
        self.cuda = FakeCuda()


class FakeMx:
    def __init__(self) -> None:
        self.calls = 0

    def synchronize(self) -> None:
        self.calls += 1


def test_clock_is_monotonic() -> None:
    first = now_ns()
    second = now_ns()
    assert second >= first
    assert ns_to_ms(2_000_000) == 2.0


def test_cuda_synchronize_wrapper() -> None:
    torch = FakeTorch()
    cuda_synchronize(torch)
    assert torch.cuda.calls == 1
    cuda_synchronize(None)


def test_mlx_synchronize_wrapper() -> None:
    mx = FakeMx()
    mlx_synchronize(mx)
    assert mx.calls == 1


def test_timed_ms() -> None:
    ticks = iter([0, 3_000_000])

    def clock() -> int:
        return next(ticks)

    value, elapsed = timed_ms(clock, lambda: "ok")
    assert value == "ok"
    assert elapsed == 3.0
