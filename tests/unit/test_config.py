from pathlib import Path

import pytest
import yaml

from inference_bench.config import load_experiment_config
from inference_bench.errors import ConfigError


def test_valid_quick_config() -> None:
    config = load_experiment_config(Path("configs/quick.yaml"))
    assert config.backend == "mlx"
    assert config.models[0].revision.startswith("989aa798")


def test_missing_file() -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_experiment_config(Path("configs/does-not-exist.yaml"))


def test_concurrency_rejected(tmp_path: Path) -> None:
    payload = yaml.safe_load(Path("configs/quick.yaml").read_text(encoding="utf-8"))
    payload["concurrency"] = 2
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    with pytest.raises(ConfigError, match="concurrency"):
        load_experiment_config(path)


def test_unpinned_revision_rejected(tmp_path: Path) -> None:
    payload = yaml.safe_load(Path("configs/quick.yaml").read_text(encoding="utf-8"))
    payload["models"][0]["revision"] = "main"
    path = tmp_path / "rev.yaml"
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    with pytest.raises(ConfigError, match="revision"):
        load_experiment_config(path)


def test_cuda_and_cpu_handoff_configs_validate() -> None:
    assert load_experiment_config(Path("configs/cuda-quick.yaml")).backend == "transformers"
    assert load_experiment_config(Path("configs/cpu-quick.yaml")).backend == "cpu"
    cuda_quant = load_experiment_config(Path("benchmarks/cuda_quantisation.yaml"))
    assert cuda_quant.measurement_count == 30
    assert cuda_quant.models[2].quant_type == "nf4"
    assert cuda_quant.models[2].double_quant is True


def test_unknown_backend_rejected(tmp_path: Path) -> None:
    payload = yaml.safe_load(Path("configs/quick.yaml").read_text(encoding="utf-8"))
    payload["backend"] = "tpu"
    path = tmp_path / "backend.yaml"
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    with pytest.raises(ConfigError):
        load_experiment_config(path)
