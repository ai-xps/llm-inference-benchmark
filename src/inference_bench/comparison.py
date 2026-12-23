"""Comparison eligibility. Incompatible memory counters are never combined."""

from __future__ import annotations

from typing import Any, Literal

Eligibility = Literal["direct", "indicative", "ineligible"]


DIRECT_KEYS = (
    "model_revision",
    "tokenizer_id",
    "prompt_sha256",
    "temperature",
    "seed",
    "max_tokens",
    "enable_thinking",
    "requested_input_tokens",
    "concurrency",
)


def compare_runs(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    mismatches = [key for key in DIRECT_KEYS if left.get(key) != right.get(key)]
    same_backend = left.get("backend") == right.get("backend")
    same_quant = (
        left.get("quant_method") == right.get("quant_method")
        and left.get("quant_bits") == right.get("quant_bits")
        and left.get("quant_group_size") == right.get("quant_group_size")
    )
    if mismatches:
        eligibility: Eligibility = "ineligible"
        reason = "direct comparison requires matching " + ", ".join(mismatches)
    elif not same_backend or not same_quant:
        eligibility = "indicative"
        reason = (
            "quantisation libraries, grouping and kernels can differ across runtimes; "
            "this comparison is implementation-specific"
        )
    else:
        eligibility = "direct"
        reason = "revision, tokenizer, prompt hash, generation settings and workload match"
    return {
        "eligibility": eligibility,
        "reason": reason,
        "left_run_id": left.get("run_id"),
        "right_run_id": right.get("run_id"),
        "memory_comparable": left.get("backend") == right.get("backend"),
    }


def memory_metric_label(backend: str) -> str:
    labels = {
        "mlx": "MLX allocator memory on unified memory (not dedicated VRAM)",
        "transformers": "CUDA allocated/reserved memory (device VRAM)",
        "cpu": "Process RSS on host RAM",
        "vllm": "Serving-runtime memory; not comparable with single-request Transformers",
    }
    return labels.get(backend, "Backend-specific memory counter")
