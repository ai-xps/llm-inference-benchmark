"""Explicit model download and local conversion. `run` never calls this module."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Literal

import yaml

from inference_bench.errors import ConfigError, InferenceBenchError

LOGGER = logging.getLogger("inference_bench")
Profile = Literal["smoke", "core", "scaling"]


def load_model_catalogue(path: Path = Path("configs/models.yaml")) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"model catalogue not found: {path}")
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ConfigError("model catalogue must be a mapping")
    return payload


def prepare_models(profile: Profile, *, catalogue_path: Path = Path("configs/models.yaml")) -> dict[str, Any]:
    catalogue = load_model_catalogue(catalogue_path)
    if profile not in catalogue:
        raise ConfigError(f"unknown prepare profile: {profile}")
    spec = catalogue[profile]
    source_dir = Path(spec["source_dir"])
    _download_pinned(spec["model_id"], spec["revision"], source_dir)
    artefacts = {"source": str(source_dir), "converted": []}
    if profile == "smoke":
        artefacts["converted"].append(
            _convert_mlx(
                source_dir,
                Path(spec["mlx_4bit_dir"]),
                quantize=True,
                q_bits=4,
            )
        )
    elif profile == "core":
        artefacts["converted"].append(_convert_mlx(source_dir, Path(spec["mlx_bf16_dir"]), quantize=False))
        artefacts["converted"].append(
            _convert_mlx(source_dir, Path(spec["mlx_8bit_dir"]), quantize=True, q_bits=8)
        )
        artefacts["converted"].append(
            _convert_mlx(source_dir, Path(spec["mlx_4bit_dir"]), quantize=True, q_bits=4)
        )
    elif profile == "scaling":
        artefacts["converted"].append(
            _convert_mlx(source_dir, Path(spec["mlx_4bit_dir"]), quantize=True, q_bits=4)
        )
    return artefacts


def _download_pinned(model_id: str, revision: str, local_dir: Path) -> None:
    from huggingface_hub import snapshot_download

    local_dir.parent.mkdir(parents=True, exist_ok=True)
    LOGGER.info("downloading %s revision %s to %s", model_id, revision, local_dir)
    snapshot_download(
        repo_id=model_id,
        revision=revision,
        local_dir=str(local_dir),
        max_workers=4,
    )
    licence = local_dir / "LICENSE"
    if not licence.exists():
        LOGGER.warning("LICENSE file was not present in %s; catalogue licence still recorded", local_dir)


def _convert_mlx(
    source_dir: Path,
    mlx_path: Path,
    *,
    quantize: bool,
    q_bits: int | None = None,
) -> dict[str, Any]:
    if mlx_path.exists():
        LOGGER.info("conversion output already exists, leaving untouched: %s", mlx_path)
        return {"path": str(mlx_path), "status": "exists"}
    try:
        from mlx_lm import convert
    except ImportError as exc:
        raise InferenceBenchError(
            "MLX-LM is required for local conversion. Install with: uv sync --extra apple"
        ) from exc
    mlx_path.parent.mkdir(parents=True, exist_ok=True)
    kwargs: dict[str, Any] = {
        "hf_path": str(source_dir),
        "mlx_path": str(mlx_path),
        "dtype": "bfloat16",
    }
    if quantize:
        kwargs.update(
            {
                "quantize": True,
                "q_bits": q_bits,
                "q_group_size": 64,
                "q_mode": "affine",
            }
        )
    LOGGER.info("converting %s -> %s (%s)", source_dir, mlx_path, kwargs)
    convert(**kwargs)
    return {
        "path": str(mlx_path),
        "status": "converted",
        "quantize": quantize,
        "q_bits": q_bits,
        "q_group_size": 64 if quantize else None,
        "dtype": "bfloat16",
    }
