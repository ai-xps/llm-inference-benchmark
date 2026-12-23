"""Pure metric calculations. Prefill is never inferred from TTFT."""

from __future__ import annotations

from inference_bench.timing import ns_to_ms


def ttft_ms(request_start_ns: int, first_token_ns: int | None) -> float | None:
    if first_token_ns is None:
        return None
    if first_token_ns < request_start_ns:
        raise ValueError("first token timestamp precedes request start")
    return ns_to_ms(first_token_ns - request_start_ns)


def e2e_latency_ms(request_start_ns: int, completion_ns: int | None) -> float | None:
    if completion_ns is None:
        return None
    if completion_ns < request_start_ns:
        raise ValueError("completion timestamp precedes request start")
    return ns_to_ms(completion_ns - request_start_ns)


def decode_tps_client(
    output_tokens: int,
    first_token_ns: int | None,
    last_token_ns: int | None,
) -> float | None:
    """Client-observed decode rate. Needs at least two output tokens."""
    if output_tokens < 2 or first_token_ns is None or last_token_ns is None:
        return None
    elapsed_s = (last_token_ns - first_token_ns) / 1_000_000_000.0
    if elapsed_s <= 0:
        return None
    return (output_tokens - 1) / elapsed_s


def prefill_tps_runtime(
    prompt_tokens: int | None,
    prompt_tps: float | None,
) -> float | None:
    """Keep a runtime-reported prefill rate only when both fields exist."""
    if prompt_tokens is None or prompt_tps is None:
        return None
    if prompt_tokens <= 0 or prompt_tps <= 0:
        return None
    return prompt_tps


def decode_tps_runtime(generation_tps: float | None) -> float | None:
    if generation_tps is None or generation_tps <= 0:
        return None
    return generation_tps


def tokens_per_second(token_count: int, elapsed_ms: float | None) -> float | None:
    if elapsed_ms is None or elapsed_ms <= 0 or token_count <= 0:
        return None
    return token_count / (elapsed_ms / 1000.0)
