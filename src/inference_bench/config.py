"""Load and validate YAML experiment configurations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from inference_bench.errors import ConfigError
from inference_bench.schemas import ExperimentConfig


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"configuration file not found: {path}")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML in {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError(f"configuration root must be a mapping: {path}")
    return raw


def load_experiment_config(path: Path) -> ExperimentConfig:
    raw = load_yaml(path)
    try:
        return ExperimentConfig.model_validate(raw)
    except ValidationError as exc:
        raise ConfigError(f"invalid configuration {path}: {exc}") from exc


def list_config_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for folder in (root / "configs", root / "benchmarks"):
        if folder.is_dir():
            files.extend(sorted(folder.glob("*.yaml")))
    return files
