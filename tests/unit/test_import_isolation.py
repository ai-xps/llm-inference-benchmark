import importlib

from inference_bench.backends.registry import list_backends
from inference_bench.environment import inspect_environment


def test_package_import_does_not_require_accelerator_packages() -> None:
    module = importlib.import_module("inference_bench.cli")
    assert module.app is not None
    snapshot = inspect_environment()
    assert "host_id" in snapshot
    source = importlib.import_module("inference_bench.backends.registry")
    assert "mlx" in source.list_backends()


def test_registry_lists_backends_without_importing_runtimes() -> None:
    assert list_backends() == ["mlx", "transformers", "cpu", "rocm", "vllm"]
