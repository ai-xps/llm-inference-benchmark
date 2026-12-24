"""Backend factory with lazy imports so missing extras do not break other hosts."""

from __future__ import annotations

from inference_bench.backends.base import Backend
from inference_bench.errors import BackendUnavailableError, ConfigError


def list_backends() -> list[str]:
    return ["mlx", "transformers", "cpu", "rocm", "vllm"]


def create_backend(name: str) -> Backend:
    if name == "mlx":
        from inference_bench.backends.mlx_backend import MlxBackend

        return MlxBackend()
    if name == "transformers":
        from inference_bench.backends.transformers_backend import TransformersBackend

        return TransformersBackend(device_preference="cuda")
    if name == "cpu":
        from inference_bench.backends.cpu_backend import CpuBackend

        return CpuBackend()
    if name == "rocm":
        from inference_bench.backends.rocm_backend import RocmBackend

        return RocmBackend()
    if name == "vllm":
        from inference_bench.backends.vllm_backend import VllmBackend

        return VllmBackend()
    raise ConfigError(f"unknown backend: {name}")


def require_available(backend: Backend) -> None:
    caps = backend.capabilities()
    if not caps.available:
        raise BackendUnavailableError(f"backend {caps.name} is unavailable: {caps.reason}")
