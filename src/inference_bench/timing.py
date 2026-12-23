"""Monotonic clocks and device-synchronisation wrappers."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any, Protocol


def now_ns() -> int:
    """Return a monotonic timestamp in nanoseconds."""
    return time.perf_counter_ns()


def ns_to_ms(delta_ns: int) -> float:
    return delta_ns / 1_000_000.0


class SupportsSynchronize(Protocol):
    def synchronize(self) -> None: ...


def mlx_synchronize(mx_module: Any | None) -> None:
    """Drain the MLX GPU queue. Evaluation is the caller's responsibility."""
    if mx_module is None:
        return
    synchronize = getattr(mx_module, "synchronize", None)
    if callable(synchronize):
        synchronize()


def cuda_synchronize(torch_module: Any | None) -> None:
    """Wait for CUDA work. Host clocks must not time unsynchronised GPU kernels."""
    if torch_module is None:
        return
    cuda = getattr(torch_module, "cuda", None)
    if cuda is None:
        return
    is_available = getattr(cuda, "is_available", None)
    if callable(is_available) and not is_available():
        return
    synchronize = getattr(cuda, "synchronize", None)
    if callable(synchronize):
        synchronize()


def timed_ms(clock: Callable[[], int], work: Callable[[], Any]) -> tuple[Any, float]:
    start = clock()
    result = work()
    return result, ns_to_ms(clock() - start)
