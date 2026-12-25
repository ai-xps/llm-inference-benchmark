#!/usr/bin/env python3
"""Download the approved Day 2 constellation models one at a time.

Requires --i-approve-downloads. Refuses cloud tags, 120B-class names, and low disk.
Does not load or run the models after pull.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

MIN_FREE_BYTES = 40 * 1024**3
BLOCKED_TOKENS = (":cloud", "-cloud", "120b", "123b", "480b")


def free_disk_bytes(path: Path) -> int:
    return shutil.disk_usage(path).free


def is_blocked(tag: str) -> bool:
    lowered = tag.lower()
    return any(token in lowered for token in BLOCKED_TOKENS)


def pull_one(tag: str) -> dict[str, Any]:
    started = datetime.now(UTC).isoformat()
    completed = subprocess.run(
        ["ollama", "pull", tag],
        check=False,
        capture_output=True,
        text=True,
        timeout=3600,
    )
    return {
        "tag": tag,
        "started_at_utc": started,
        "finished_at_utc": datetime.now(UTC).isoformat(),
        "return_code": completed.returncode,
        "stdout_tail": (completed.stdout or "")[-1500:],
        "stderr_tail": (completed.stderr or "")[-1500:],
        "success": completed.returncode == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=Path("research/day2_download_plan.yaml"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--i-approve-downloads", action="store_true")
    args = parser.parse_args()
    if not args.i_approve_downloads:
        parser.error("Refusing to download without --i-approve-downloads")

    plan = yaml.safe_load(args.plan.read_text(encoding="utf-8"))
    report: dict[str, Any] = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "plan": str(args.plan),
        "free_disk_bytes_before": free_disk_bytes(Path.home()),
        "pulls": [],
    }
    if report["free_disk_bytes_before"] < MIN_FREE_BYTES:
        report["stopped"] = "insufficient_free_disk"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return 2

    for item in plan.get("models") or []:
        tag = str(item["tag"])
        if is_blocked(tag):
            report["pulls"].append({"tag": tag, "success": False, "error": "blocked_tag"})
            continue
        if free_disk_bytes(Path.home()) < MIN_FREE_BYTES:
            report["stopped"] = "insufficient_free_disk_during_pulls"
            break
        print(f"Pulling {tag} ...", flush=True)
        report["pulls"].append(pull_one(tag))

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["free_disk_bytes_after"] = free_disk_bytes(Path.home())
    report["success_count"] = sum(1 for item in report["pulls"] if item.get("success"))
    report["failure_count"] = sum(1 for item in report["pulls"] if not item.get("success"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Download report: {args.output}")
    print(f"success={report['success_count']} failure={report['failure_count']}")
    return 0 if report["failure_count"] == 0 and "stopped" not in report else 1


if __name__ == "__main__":
    raise SystemExit(main())
