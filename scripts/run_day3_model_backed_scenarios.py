#!/usr/bin/env python3
"""Run a frozen 30-scenario synthetic subset against one local coordinator.

This is a compatibility and contract smoke with a live model. It is not a
scenario quality ranking and does not promote forecast scores.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

DEFAULT_OLLAMA = "http://127.0.0.1:11434"
HEADROOM_BYTES = 18 * 1024**3


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def memory_available_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.virtual_memory().available)
    except Exception:
        return None


def chat(base_url: str, model: str, prompt: str) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    started = time.perf_counter()
    request = urllib.request.Request(
        base_url.rstrip("/") + "/api/chat",
        data=json.dumps(
            {
                "model": model,
                "stream": False,
                "think": False,
                "keep_alive": "5m",
                "messages": [{"role": "user", "content": prompt}],
                "options": {"temperature": 0, "num_predict": 96},
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        payload = json.loads(response.read().decode("utf-8"))
    content = str((payload.get("message") or {}).get("content") or "")
    return {
        "success": bool(content.strip()),
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "content": content,
        "eval_count": payload.get("eval_count"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", type=Path, default=Path("research/day3_model_backed_scenarios.yaml"))
    parser.add_argument("--model", default="qwen3:8b")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not _is_loopback_url(args.ollama_url):
        parser.error("Only loopback endpoints are allowed.")

    spec = yaml.safe_load(args.scenarios.read_text(encoding="utf-8"))
    available = memory_available_bytes()
    report: dict[str, Any] = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "model": args.model,
        "quality_claim": False,
        "forecast_promoted": False,
        "memory_available_bytes_before": available,
        "records": [],
    }
    if available is not None and available < HEADROOM_BYTES:
        report["stopped"] = "insufficient_memory_headroom"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return 2

    for item in spec["scenarios"]:
        record = {"id": item["id"], "prompt_sha256": sha256_text(item["prompt"])}
        try:
            result = chat(args.ollama_url, args.model, item["prompt"])
            content = result.pop("content")
            missing = [token for token in item["must_include"] if token.lower() not in content.lower()]
            record.update(result)
            record["output_sha256"] = sha256_text(content)
            record["output_char_count"] = len(content)
            record["token_check_pass"] = not missing
            record["missing_tokens"] = missing
        except Exception as exc:
            record.update(
                {
                    "success": False,
                    "token_check_pass": False,
                    "error": type(exc).__name__,
                    "detail": str(exc)[:240],
                }
            )
        report["records"].append(record)
        print(f"{item['id']} success={record.get('success')} token_check={record.get('token_check_pass')}", flush=True)

    try:
        request = urllib.request.Request(
            args.ollama_url.rstrip("/") + "/api/generate",
            data=json.dumps({"model": args.model, "keep_alive": 0}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(request, timeout=30).read()
    except Exception:
        pass

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["scenario_count"] = len(report["records"])
    report["success_count"] = sum(1 for item in report["records"] if item.get("success"))
    report["token_check_pass_count"] = sum(1 for item in report["records"] if item.get("token_check_pass"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Model-backed scenario report: {args.output}")
    return 0 if report["success_count"] == report["scenario_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
