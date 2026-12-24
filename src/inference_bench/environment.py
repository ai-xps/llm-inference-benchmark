"""Hardware and runtime inspection. Serial numbers are never persisted."""

from __future__ import annotations

import hashlib
import os
import platform
import shutil
import socket
import subprocess
import sys
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path
from typing import Any

import psutil

from inference_bench.provenance import git_state
from inference_bench.storage import write_json


def _run(command: list[str]) -> str | None:
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip() or None


def machine_uuid() -> str:
    if sys.platform == "darwin":
        output = _run(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"])
        if output:
            for line in output.splitlines():
                if "IOPlatformUUID" in line:
                    return line.split("=", 1)[-1].strip().strip('"')
    node = uuid_fallback()
    return node


def uuid_fallback() -> str:
    return f"{socket.gethostname()}|{platform.node()}|{os.getuid() if hasattr(os, 'getuid') else 0}"


def host_id() -> str:
    material = f"{socket.gethostname()}|{machine_uuid()}".encode()
    return hashlib.sha256(material).hexdigest()


def package_version(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def apple_chip_name() -> str | None:
    if sys.platform != "darwin":
        return None
    brand = _run(["sysctl", "-n", "machdep.cpu.brand_string"])
    return brand


def cpu_model() -> str | None:
    if sys.platform == "darwin":
        return apple_chip_name()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        for line in cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[-1].strip() or None
    processor = platform.processor()
    return processor or None


def detect_cuda() -> dict[str, Any]:
    info: dict[str, Any] = {
        "torch_importable": False,
        "cuda_available": False,
        "device_count": 0,
        "device_name": None,
        "vram_total_bytes": None,
        "driver": None,
        "cuda_runtime": None,
    }
    try:
        import torch
    except ImportError:
        return info
    info["torch_importable"] = True
    info["torch_version"] = getattr(torch, "__version__", None)
    hip = getattr(getattr(torch, "version", None), "hip", None)
    info["hip_version"] = hip
    cuda_available = bool(getattr(torch, "cuda", None) and torch.cuda.is_available())
    if hip:
        info["cuda_available"] = False
        info["note"] = "PyTorch HIP/ROCm is present; this host is not labelled NVIDIA CUDA"
        return info
    info["cuda_available"] = cuda_available
    if not cuda_available:
        return info
    info["device_count"] = int(torch.cuda.device_count())
    if info["device_count"] > 0:
        info["device_name"] = torch.cuda.get_device_name(0)
        props = torch.cuda.get_device_properties(0)
        info["vram_total_bytes"] = int(getattr(props, "total_memory", 0) or 0)
    info["cuda_runtime"] = getattr(getattr(torch, "version", None), "cuda", None)
    smi = _run(
        [
            "nvidia-smi",
            "--query-gpu=driver_version",
            "--format=csv,noheader",
        ]
    )
    info["driver"] = smi.splitlines()[0] if smi else None
    return info


def detect_rocm() -> dict[str, Any]:
    info = {"available": False, "device_name": None}
    try:
        import torch
    except ImportError:
        return info
    hip = getattr(getattr(torch, "version", None), "hip", None)
    if hip and torch.cuda.is_available():
        info["available"] = True
        info["hip_version"] = hip
        if torch.cuda.device_count() > 0:
            info["device_name"] = torch.cuda.get_device_name(0)
    return info


def detect_mlx() -> dict[str, Any]:
    info: dict[str, Any] = {
        "mlx_importable": False,
        "mlx_lm_importable": False,
        "metal_available": None,
        "mlx_version": package_version("mlx"),
        "mlx_lm_version": package_version("mlx-lm"),
    }
    try:
        import mlx.core as mx
    except ImportError:
        return info
    info["mlx_importable"] = True
    metal = getattr(mx, "metal", None)
    is_available = getattr(metal, "is_available", None) if metal is not None else None
    if callable(is_available):
        info["metal_available"] = bool(is_available())
    try:
        import mlx_lm  # noqa: F401
    except ImportError:
        return info
    info["mlx_lm_importable"] = True
    return info


def neural_accelerator_status(os_version: str, mlx_info: dict[str, Any]) -> dict[str, Any]:
    """Record M5 Neural Accelerator prerequisites without claiming activation."""
    version_parts = []
    for part in os_version.split("."):
        if part.isdigit():
            version_parts.append(int(part))
    macos_floor_met = tuple(version_parts[:2]) >= (26, 2) if version_parts else False
    return {
        "macos_26_2_or_later": macos_floor_met,
        "mlx_importable": bool(mlx_info.get("mlx_importable")),
        "activation_verified": False,
        "note": (
            "macOS version and MLX import are recorded. Neural Accelerator use is not "
            "claimed unless a later runtime probe verifies it."
        ),
    }


def inspect_environment() -> dict[str, Any]:
    uname = platform.uname()
    mlx_info = detect_mlx()
    cuda_info = detect_cuda()
    disk = shutil.disk_usage(Path.cwd())
    vm = psutil.virtual_memory()
    os_version = platform.mac_ver()[0] if sys.platform == "darwin" else uname.release
    payload = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "host_id": host_id(),
        "os_name": uname.system,
        "os_version": os_version,
        "arch": uname.machine,
        "python_version": sys.version.split()[0],
        "python_executable": Path(sys.executable).name,
        "cpu_count": os.cpu_count(),
        "cpu_model": cpu_model(),
        "chip": apple_chip_name(),
        "git": git_state(),
        "memory_total_bytes": int(vm.total),
        "memory_available_bytes": int(vm.available),
        "disk_total_bytes": int(disk.total),
        "disk_free_bytes": int(disk.free),
        "mlx": mlx_info,
        "cuda": cuda_info,
        "rocm": detect_rocm(),
        "packages": {
            "torch": package_version("torch"),
            "transformers": package_version("transformers"),
            "numpy": package_version("numpy"),
            "psutil": package_version("psutil"),
            "bitsandbytes": package_version("bitsandbytes"),
            "vllm": package_version("vllm"),
        },
        "neural_accelerator": neural_accelerator_status(os_version, mlx_info),
    }
    return payload


def write_environment_snapshot(output_dir: Path) -> Path:
    snapshot = inspect_environment()
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    path = output_dir / "environment" / f"{stamp}_{snapshot['host_id'][:12]}.json"
    write_json(path, snapshot)
    return path
