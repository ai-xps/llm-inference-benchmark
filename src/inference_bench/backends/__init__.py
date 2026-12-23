"""Backend adapters. Platform packages are imported lazily by each adapter."""

from inference_bench.backends.base import BackendCapabilities
from inference_bench.backends.registry import create_backend, list_backends

__all__ = ["BackendCapabilities", "create_backend", "list_backends"]
