"""Comparison eligibility. Incompatible memory counters are never combined."""

from __future__ import annotations

from typing import Any, Literal

Eligibility = Literal[
    "direct",
    "controlled_cross_runtime",
    "indicative",
    "ineligible",
]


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
    same_host = _same_optional(left.get("host_id"), right.get("host_id"))
    same_quant = _same_quant(left, right)
    if mismatches:
        eligibility: Eligibility = "ineligible"
        reason = "direct comparison requires matching " + ", ".join(mismatches)
    elif same_backend and same_quant and same_host:
        eligibility = "direct"
        reason = "host, backend, revision, tokenizer, prompt hash, generation settings and workload match"
    elif same_backend and same_quant and not same_host:
        eligibility = "indicative"
        reason = "same backend and quantisation, but the hosts differ"
    elif (not same_backend) and _unquantised(left) and _unquantised(right):
        eligibility = "controlled_cross_runtime"
        reason = (
            "unquantised BF16 source revision, tokenizer, prompt and generation settings match; "
            "runtime and hardware are the experimental variables"
        )
    elif not same_backend or not same_quant:
        eligibility = "indicative"
        reason = (
            "quantisation libraries, grouping and kernels can differ across runtimes; "
            "this comparison is implementation-specific"
        )
    else:
        eligibility = "ineligible"
        reason = "runs are not comparable under the frozen protocol"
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
        "rocm": "ROCm/HIP allocated memory on the AMD accelerator",
        "cpu": "Process RSS on host RAM",
        "vllm": "Serving-runtime memory; not comparable with single-request Transformers",
    }
    return labels.get(backend, "Backend-specific memory counter")


def _same_quant(left: dict[str, Any], right: dict[str, Any]) -> bool:
    keys = ("quant_method", "quant_bits", "quant_group_size", "quant_type", "double_quant")
    return all(left.get(key) == right.get(key) for key in keys)


def _unquantised(run: dict[str, Any]) -> bool:
    method = str(run.get("quant_method") or "none").lower()
    bits = run.get("quant_bits")
    return method in {"none", "bf16", "bfloat16"} or bits in {None, 16}


def _same_optional(left: Any, right: Any) -> bool:
    if left is None or right is None:
        return True
    return left == right
