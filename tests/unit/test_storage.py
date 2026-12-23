from pathlib import Path

import pytest

from inference_bench.schemas import RunRecord
from inference_bench.storage import append_record, raw_jsonl_path, read_jsonl


def _record(**overrides):
    payload = dict(
        run_id="r1",
        experiment_id="exp",
        batch_id="b1",
        timestamp_utc="2026-12-22T00:00:00+00:00",
        host_id="abc",
        os_name="Darwin",
        os_version="27.3",
        arch="arm64",
        hardware={},
        backend="mlx",
        runtime_versions={},
        model_id="Qwen/Qwen3-8B",
        model_revision="b968826d9c46dd6066d109eabc6255188de91218",
        tokenizer_id="Qwen/Qwen3-8B",
        quant_method="mlx-affine",
        quant_bits=4,
        quant_group_size=64,
        compute_dtype="bfloat16",
        prompt_id="ctx-128",
        prompt_sha256="00",
        requested_input_tokens=128,
        actual_input_tokens=128,
        actual_output_tokens=8,
        warmup=False,
        concurrency=1,
        temperature=0.0,
        seed=0,
        max_tokens=128,
        enable_thinking=False,
        load_time_ms=1.0,
        ttft_ms=2.0,
        prefill_tps_runtime=None,
        decode_tps_client=10.0,
        decode_tps_runtime=None,
        e2e_latency_ms=20.0,
        process_rss_before_bytes=1,
        process_rss_peak_bytes=2,
        backend_memory_active_bytes=None,
        backend_memory_cache_bytes=None,
        backend_memory_peak_bytes=None,
        accelerator_name=None,
        accelerator_memory_total_bytes=None,
        accelerator_memory_free_bytes=None,
        system_memory_available_bytes=None,
        model_size_bytes=None,
        success=True,
        error_type=None,
        error_message=None,
        finish_reason="length",
        metric_provenance={"prefill_tps_runtime": "unavailable"},
        config_snapshot_path=None,
    )
    payload.update(overrides)
    return RunRecord.model_validate(payload)


def test_append_only_and_null_metrics(tmp_path: Path) -> None:
    path = raw_jsonl_path(tmp_path, "exp", "batch1", "20261222T000000Z")
    append_record(path, _record())
    append_record(path, _record(run_id="r2", success=False, ttft_ms=None, error_type="RuntimeError"))
    rows = read_jsonl(path)
    assert len(rows) == 2
    assert rows[0]["prefill_tps_runtime"] is None
    assert rows[1]["success"] is False
    with pytest.raises(FileExistsError):
        raw_jsonl_path(tmp_path, "exp", "batch1", "20261222T000000Z")
