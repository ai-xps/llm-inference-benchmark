#!/usr/bin/env python3
"""Indicative LM Studio vs Ollama comparison for Nomic embedding.

The artefacts are not proven identical, so the result is labelled indicative.
Also records a sequential load/unload residency observation. No soak claim.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_LM_STUDIO = "http://127.0.0.1:1234"
DEFAULT_OLLAMA = "http://127.0.0.1:11434"
PROMPT = "runtime comparison embedding probe"
REPEATS = 10


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def _json_request(
    base_url: str,
    path: str,
    body: dict[str, Any] | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="GET" if body is None else "POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, dict):
            raise RuntimeError("unexpected_json_shape")
        return payload


def memory_available_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.virtual_memory().available)
    except Exception:
        return None


def time_ollama_embed(base_url: str) -> dict[str, Any]:
    started = time.perf_counter()
    payload = _json_request(
        base_url,
        "/api/embed",
        {"model": "nomic-embed-text:latest", "input": PROMPT, "keep_alive": "2m"},
    )
    vector = (payload.get("embeddings") or [[]])[0]
    return {
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "dimensions": len(vector),
        "load_duration_ns": payload.get("load_duration"),
        "success": bool(vector),
    }


def time_lms_embed(base_url: str, model: str) -> dict[str, Any]:
    started = time.perf_counter()
    payload = _json_request(
        base_url,
        "/v1/embeddings",
        {"model": model, "input": PROMPT},
    )
    data = payload.get("data") or []
    vector = (data[0] or {}).get("embedding") if data else []
    return {
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "dimensions": len(vector or []),
        "success": bool(vector),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--lms-model", default="text-embedding-nomic-embed-text-v1.5")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not _is_loopback_url(args.lm_studio_url) or not _is_loopback_url(args.ollama_url):
        parser.error("Only loopback endpoints are allowed.")

    report: dict[str, Any] = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "comparison_label": "indicative_not_identical_artefacts",
        "soak_hours_claimed": 0,
        "memory_available_bytes_before": memory_available_bytes(),
        "ollama": [],
        "lm_studio": [],
        "residency": {},
    }

    # Cold-ish first call, then warm repeats. One runtime at a time.
    report["ollama"].append({"kind": "first", **time_ollama_embed(args.ollama_url)})
    for index in range(REPEATS):
        report["ollama"].append({"kind": "repeat", "index": index, **time_ollama_embed(args.ollama_url)})
    try:
        _json_request(
            args.ollama_url,
            "/api/generate",
            {"model": "nomic-embed-text:latest", "keep_alive": 0},
            timeout=30,
        )
    except Exception:
        pass

    load = subprocess.run(
        ["lms", "load", args.lms_model, "--ttl", "120", "-y"],
        check=False,
        capture_output=True,
        text=True,
        timeout=180,
    )
    report["lm_studio_load_return_code"] = load.returncode
    if load.returncode == 0:
        report["lm_studio"].append({"kind": "first", **time_lms_embed(args.lm_studio_url, args.lms_model)})
        for index in range(REPEATS):
            report["lm_studio"].append(
                {
                    "kind": "repeat",
                    "index": index,
                    **time_lms_embed(args.lm_studio_url, args.lms_model),
                }
            )
    subprocess.run(["lms", "unload", args.lms_model], check=False, capture_output=True, text=True, timeout=60)

    report["residency"] = {
        "policy": "do_not_load_duplicate_nomic_or_gpt_oss_120b_in_both_runtimes",
        "after_comparison_memory_available_bytes": memory_available_bytes(),
        "six_hour_soak": "not_run",
        "six_hour_soak_reason": "A supervised six-hour soak was not started in this session.",
    }
    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Runtime comparison: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
