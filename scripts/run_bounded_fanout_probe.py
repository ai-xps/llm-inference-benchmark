#!/usr/bin/env python3
"""Bounded fan-out probe with concurrency 2 after the sequential path.

This records whether two loopback requests can run together. It is not a
multi-agent capability claim.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_OLLAMA = "http://127.0.0.1:11434"


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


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
                "keep_alive": "1m",
                "messages": [{"role": "user", "content": prompt}],
                "options": {"temperature": 0, "num_predict": 32},
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = json.loads(response.read().decode("utf-8"))
    content = str((payload.get("message") or {}).get("content") or "")
    return {
        "success": bool(content.strip()),
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "output_char_count": len(content),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--model", default="granite4:350m")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(chat, args.ollama_url, args.model, "Reply with the single word: alpha"),
            pool.submit(chat, args.ollama_url, args.model, "Reply with the single word: beta"),
        ]
        records = [item.result() for item in futures]
    report = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "concurrency": 2,
        "model": args.model,
        "multi_agent_claim": False,
        "wall_ms": round((time.perf_counter() - started) * 1000, 1),
        "records": records,
        "success_count": sum(1 for item in records if item["success"]),
    }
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
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Fan-out probe: {args.output} success={report['success_count']}/2")
    return 0 if report["success_count"] == 2 else 1


if __name__ == "__main__":
    raise SystemExit(main())
