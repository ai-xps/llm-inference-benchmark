"""Append-only JSONL persistence. Raw files are never overwritten."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from inference_bench.schemas import RunRecord


def utc_stamp() -> str:
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


def new_batch_id() -> str:
    return uuid4().hex[:12]


def raw_jsonl_path(output_dir: Path, experiment_id: str, batch_id: str, stamp: str) -> Path:
    folder = output_dir / "raw" / experiment_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{stamp}_{batch_id}.jsonl"
    if path.exists():
        raise FileExistsError(f"refusing to overwrite raw results: {path}")
    return path


def append_record(path: Path, record: RunRecord) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record.model_dump(mode="json"), ensure_ascii=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                payload = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSONL at {path}:{line_no}") from exc
            if not isinstance(payload, dict):
                raise ValueError(f"JSONL record must be an object at {path}:{line_no}")
            records.append(payload)
    return records


def iter_raw_records(results_dir: Path) -> list[dict[str, Any]]:
    raw_root = results_dir / "raw" if (results_dir / "raw").is_dir() else results_dir
    records: list[dict[str, Any]] = []
    if not raw_root.exists():
        return records
    for path in sorted(raw_root.rglob("*.jsonl")):
        records.extend(read_jsonl(path))
    return records


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
