"""Process and system memory observations. Names stay backend-specific."""

from __future__ import annotations

import os
from typing import Any

import psutil

from inference_bench.schemas import MemorySnapshot


def process_rss_bytes() -> int:
    return int(psutil.Process(os.getpid()).memory_info().rss)


def system_available_bytes() -> int:
    return int(psutil.virtual_memory().available)


def cpu_percent() -> float:
    return float(psutil.cpu_percent(interval=None))


def host_memory_snapshot() -> MemorySnapshot:
    return MemorySnapshot(
        process_rss_bytes=process_rss_bytes(),
        system_memory_available_bytes=system_available_bytes(),
        cpu_percent=cpu_percent(),
        memory_pressure=_memory_pressure(),
    )


def _memory_pressure() -> str | None:
    vm = psutil.virtual_memory()
    # macOS exposes percent used; this is a host-pressure proxy, not GPU VRAM.
    if vm.percent >= 90:
        return "high"
    if vm.percent >= 75:
        return "moderate"
    return "normal"


def merge_snapshots(host: MemorySnapshot, backend: MemorySnapshot) -> MemorySnapshot:
    data: dict[str, Any] = host.model_dump()
    for key, value in backend.model_dump().items():
        if value is not None:
            data[key] = value
    if data.get("process_rss_bytes") is None:
        data["process_rss_bytes"] = host.process_rss_bytes
    return MemorySnapshot.model_validate(data)
