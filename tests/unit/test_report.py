from pathlib import Path

from inference_bench.reporting.aggregate import aggregate_records
from inference_bench.reporting.report import generate_report
from inference_bench.schemas import RunRecord
from inference_bench.storage import append_record


def test_report_from_fixture_jsonl(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "quantisation-apple"
    raw.mkdir(parents=True)
    path = raw / "sample.jsonl"
    record = RunRecord.model_validate(
        {
            "run_id": "run-1",
            "experiment_id": "quantisation-apple",
            "batch_id": "b",
            "timestamp_utc": "2026-12-22T00:00:00+00:00",
            "host_id": "h",
            "os_name": "Darwin",
            "os_version": "27.3",
            "arch": "arm64",
            "hardware": {},
            "backend": "mlx",
            "runtime_versions": {},
            "model_id": "Qwen/Qwen3-8B",
            "model_revision": "b968826d9c46dd6066d109eabc6255188de91218",
            "tokenizer_id": "Qwen/Qwen3-8B",
            "quant_method": "mlx-affine",
            "quant_bits": 4,
            "quant_group_size": 64,
            "compute_dtype": "bfloat16",
            "prompt_id": "ctx-2048",
            "prompt_sha256": "abc",
            "requested_input_tokens": 2048,
            "actual_input_tokens": 2048,
            "actual_output_tokens": 16,
            "warmup": False,
            "concurrency": 1,
            "temperature": 0.0,
            "seed": 0,
            "max_tokens": 128,
            "enable_thinking": False,
            "load_time_ms": 10.0,
            "ttft_ms": 12.0,
            "prefill_tps_runtime": None,
            "decode_tps_client": 40.0,
            "decode_tps_runtime": 41.0,
            "e2e_latency_ms": 400.0,
            "process_rss_before_bytes": 1,
            "process_rss_peak_bytes": 2,
            "backend_memory_active_bytes": 3,
            "backend_memory_cache_bytes": 4,
            "backend_memory_peak_bytes": 5,
            "accelerator_name": "apple-gpu-unified-memory",
            "accelerator_memory_total_bytes": None,
            "accelerator_memory_free_bytes": None,
            "system_memory_available_bytes": 6,
            "model_size_bytes": 7,
            "success": True,
            "error_type": None,
            "error_message": None,
            "finish_reason": "length",
            "metric_provenance": {},
            "config_snapshot_path": None,
        }
    )
    append_record(path, record)
    summary = aggregate_records([record.model_dump(mode="json")])
    assert summary["groups"][0]["metrics"]["ttft_ms"]["median"] == 12.0
    output = tmp_path / "report.md"
    payload = generate_report(tmp_path, output, tmp_path / "figures")
    assert output.is_file()
    text = output.read_text(encoding="utf-8")
    assert "run-1" in text
    assert payload["record_count"] == 1
    assert "figures/" in text or "No figures were generated" in text
    csv_path = tmp_path / "processed" / "quantisation-apple" / "summary.csv"
    assert csv_path.is_file()


def test_recommendations_exclude_smoke_when_core_groups_exist() -> None:
    from inference_bench.reporting.report import _recommendations

    summary = {
        "groups": [
            {
                "experiment_id": "smoke-apple",
                "model_id": "Qwen/Qwen2.5-1.5B-Instruct",
                "quant_bits": 4,
                "prompt_id": "smoke-128",
                "run_ids": ["smoke-run"],
                "metrics": {
                    "ttft_ms": {"median": 10.0},
                    "decode_tps_client": {"median": 300.0},
                    "backend_memory_peak_bytes": {"median": 100.0},
                },
            },
            {
                "experiment_id": "quantisation-apple",
                "model_id": "Qwen/Qwen3-8B",
                "quant_bits": 4,
                "prompt_id": "ctx-2048",
                "run_ids": ["core-run"],
                "metrics": {
                    "ttft_ms": {"median": 600.0},
                    "decode_tps_client": {"median": 100.0},
                    "backend_memory_peak_bytes": {"median": 5000.0},
                },
            },
        ]
    }
    text = "\n".join(_recommendations(summary))
    assert "core-run" in text
    assert "smoke-run" not in text
    assert "Qwen/Qwen3-8B" in text
