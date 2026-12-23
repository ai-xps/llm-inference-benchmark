"""Derive summaries from append-only raw records."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Any

from inference_bench.statistics import summarise
from inference_bench.storage import iter_raw_records, write_json

METRIC_FIELDS = (
    "ttft_ms",
    "prefill_tps_runtime",
    "decode_tps_client",
    "decode_tps_runtime",
    "e2e_latency_ms",
    "load_time_ms",
    "process_rss_peak_bytes",
    "backend_memory_peak_bytes",
)


def group_key(record: dict[str, Any]) -> tuple[Any, ...]:
    return (
        record.get("experiment_id"),
        record.get("backend"),
        record.get("model_id"),
        record.get("quant_bits"),
        record.get("prompt_id"),
        record.get("requested_input_tokens"),
    )


def aggregate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    failures: list[dict[str, Any]] = []
    warmups = 0
    for record in records:
        if record.get("warmup"):
            warmups += 1
            continue
        if not record.get("success"):
            failures.append(
                {
                    "run_id": record.get("run_id"),
                    "experiment_id": record.get("experiment_id"),
                    "error_type": record.get("error_type"),
                    "error_message": record.get("error_message"),
                }
            )
            continue
        grouped[group_key(record)].append(record)

    groups: list[dict[str, Any]] = []
    for key, rows in grouped.items():
        metrics = {}
        for field in METRIC_FIELDS:
            values = [float(row[field]) for row in rows if row.get(field) is not None]
            metrics[field] = summarise(values)
        groups.append(
            {
                "experiment_id": key[0],
                "backend": key[1],
                "model_id": key[2],
                "quant_bits": key[3],
                "prompt_id": key[4],
                "requested_input_tokens": key[5],
                "successful_measured_runs": len(rows),
                "run_ids": [row.get("run_id") for row in rows],
                "metrics": metrics,
                "memory_label": _memory_label(str(key[1])),
            }
        )
    groups.sort(
        key=lambda item: (
            str(item["experiment_id"]),
            int(item["quant_bits"] or 0),
            int(item["requested_input_tokens"] or 0),
            str(item["prompt_id"]),
        )
    )
    return {
        "record_count": len(records),
        "warmup_records": warmups,
        "failed_measured_runs": failures,
        "groups": groups,
        "notes": [
            "Warm-up records are excluded from summary statistics.",
            "Missing metrics remain absent from summaries rather than being treated as zero.",
            "p95 from ten or fewer runs is exploratory.",
        ],
    }


def _memory_label(backend: str) -> str:
    from inference_bench.comparison import memory_metric_label

    return memory_metric_label(backend)


def write_summaries(results_dir: Path, summary: dict[str, Any], experiment_id: str) -> dict[str, Path]:
    processed = results_dir / "processed" / experiment_id
    processed.mkdir(parents=True, exist_ok=True)
    json_path = processed / "summary.json"
    csv_path = processed / "summary.csv"
    write_json(json_path, summary)
    _write_csv(csv_path, summary)
    return {"json": json_path, "csv": csv_path}


def _write_csv(path: Path, summary: dict[str, Any]) -> None:
    fieldnames = [
        "experiment_id",
        "backend",
        "model_id",
        "quant_bits",
        "prompt_id",
        "requested_input_tokens",
        "successful_measured_runs",
        "ttft_ms_median",
        "decode_tps_client_median",
        "e2e_latency_ms_median",
        "backend_memory_peak_bytes_median",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for group in summary.get("groups", []):
            metrics = group.get("metrics", {})
            writer.writerow(
                {
                    "experiment_id": group.get("experiment_id"),
                    "backend": group.get("backend"),
                    "model_id": group.get("model_id"),
                    "quant_bits": group.get("quant_bits"),
                    "prompt_id": group.get("prompt_id"),
                    "requested_input_tokens": group.get("requested_input_tokens"),
                    "successful_measured_runs": group.get("successful_measured_runs"),
                    "ttft_ms_median": _median(metrics, "ttft_ms"),
                    "decode_tps_client_median": _median(metrics, "decode_tps_client"),
                    "e2e_latency_ms_median": _median(metrics, "e2e_latency_ms"),
                    "backend_memory_peak_bytes_median": _median(metrics, "backend_memory_peak_bytes"),
                }
            )


def _median(metrics: dict[str, Any], field: str) -> Any:
    payload = metrics.get(field) or {}
    return payload.get("median")


def aggregate_from_disk(results_dir: Path) -> dict[str, Any]:
    return aggregate_records(iter_raw_records(results_dir))
