import pytest

from inference_bench.metrics import (
    decode_tps_client,
    decode_tps_runtime,
    e2e_latency_ms,
    prefill_tps_runtime,
    ttft_ms,
)


def test_ttft_and_latency() -> None:
    assert ttft_ms(1_000_000, 3_000_000) == 2.0
    assert e2e_latency_ms(1_000_000, 6_000_000) == 5.0
    assert ttft_ms(1_000_000, None) is None


def test_ttft_rejects_inverted_clock() -> None:
    with pytest.raises(ValueError):
        ttft_ms(5, 1)


def test_decode_requires_two_tokens() -> None:
    assert decode_tps_client(1, 0, 1_000_000) is None
    value = decode_tps_client(5, 0, 1_000_000_000)
    assert value == 4.0


def test_prefill_not_inferred_from_missing_runtime() -> None:
    assert prefill_tps_runtime(None, 12.0) is None
    assert prefill_tps_runtime(128, None) is None
    assert prefill_tps_runtime(128, 64.0) == 64.0
    assert decode_tps_runtime(None) is None
