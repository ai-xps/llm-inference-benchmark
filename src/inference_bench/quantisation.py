"""Explicit quantisation records. MLX affine and bitsandbytes are different implementations."""

from __future__ import annotations

from typing import Any

from inference_bench.errors import ConfigError
from inference_bench.schemas import ModelSpec


def quantisation_record(model: ModelSpec) -> dict[str, Any]:
    """Return the quantisation fields that must be stored with every run."""
    return {
        "quant_method": model.quant_method,
        "quant_bits": model.quant_bits,
        "quant_group_size": model.quant_group_size,
        "quant_type": model.quant_type,
        "double_quant": model.double_quant,
        "llm_int8_threshold": model.llm_int8_threshold,
        "compute_dtype": model.compute_dtype,
    }


def is_unquantised(model: ModelSpec) -> bool:
    method = (model.quant_method or "none").lower()
    return method in {"none", "bf16", "bfloat16"} or model.quant_bits in {None, 16}


def require_cuda_quantisation(model: ModelSpec) -> dict[str, Any] | None:
    """Validate a CUDA/ROCm bitsandbytes request. Unquantised loads return None."""
    if is_unquantised(model):
        return None
    if model.quant_method != "bitsandbytes":
        raise ConfigError(
            "CUDA and ROCm low-bit loads must set quant_method=bitsandbytes; "
            "MLX affine artefacts are not loaded as CUDA quantisation"
        )
    if model.quant_bits == 8:
        return {
            "load_in_8bit": True,
            "llm_int8_threshold": model.llm_int8_threshold if model.llm_int8_threshold is not None else 6.0,
        }
    if model.quant_bits == 4:
        if model.quant_type not in {"nf4", "fp4"}:
            raise ConfigError("4-bit bitsandbytes loads must set quant_type to nf4 or fp4")
        if model.double_quant is None:
            raise ConfigError("4-bit bitsandbytes loads must set double_quant explicitly")
        return {
            "load_in_4bit": True,
            "bnb_4bit_quant_type": model.quant_type,
            "bnb_4bit_use_double_quant": model.double_quant,
            "bnb_4bit_compute_dtype": model.compute_dtype,
        }
    raise ConfigError(f"unsupported CUDA quant_bits: {model.quant_bits}")
