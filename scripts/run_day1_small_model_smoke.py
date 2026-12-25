#!/usr/bin/env python3
"""Bounded Day-1 smoke of already-installed small local models.

Loads only named small models, sends one synthetic request, then unloads.
Does not download models, bind beyond loopback, or record private prompts.
This is a compatibility smoke, not a quality or ranking result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_LM_STUDIO = "http://127.0.0.1:1234"
DEFAULT_OLLAMA = "http://127.0.0.1:11434"
SYNTHETIC_CHAT = "Reply with the single word: ready"
SYNTHETIC_EMBED = "local inventory smoke"
HEADROOM_BYTES = 18 * 1024**3


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def _json_request(
    base_url: str,
    path: str,
    *,
    method: str = "GET",
    body: dict[str, Any] | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    data = None
    headers = {"Accept": "application/json", "User-Agent": "ai-xps-day1-smoke/1.0"}
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + path, data=data, headers=headers, method=method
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


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _strip_ansi(value: str) -> str:
    cleaned = []
    skip = False
    for char in value:
        if char == "\u001b":
            skip = True
            continue
        if skip:
            if char.isalpha():
                skip = False
            continue
        cleaned.append(char)
    return "".join(cleaned)


def ollama_unload(base_url: str, model: str) -> None:
    try:
        _json_request(
            base_url,
            "/api/generate",
            method="POST",
            body={"model": model, "keep_alive": 0},
            timeout=30.0,
        )
    except (urllib.error.URLError, TimeoutError, RuntimeError, json.JSONDecodeError):
        return


def smoke_ollama_chat(base_url: str, model: str) -> dict[str, Any]:
    started = time.perf_counter()
    record: dict[str, Any] = {
        "runtime": "ollama",
        "model": model,
        "kind": "chat",
        "prompt_sha256": sha256_text(SYNTHETIC_CHAT),
    }
    try:
        payload = _json_request(
            base_url,
            "/api/chat",
            method="POST",
            body={
                "model": model,
                "stream": False,
                "think": False,
                "keep_alive": "30s",
                "messages": [{"role": "user", "content": SYNTHETIC_CHAT}],
                "options": {"temperature": 0, "num_predict": 64},
            },
        )
        content = str((payload.get("message") or {}).get("content") or "")
        record.update(
            {
                "success": bool(content.strip()),
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
                "load_duration_ns": payload.get("load_duration"),
                "prompt_eval_count": payload.get("prompt_eval_count"),
                "eval_count": payload.get("eval_count"),
                "output_sha256": sha256_text(content),
                "output_char_count": len(content),
                "contains_ready_token": "ready" in content.lower(),
            }
        )
        if not content.strip():
            record["error"] = "empty_chat_content"
    except Exception as exc:
        record.update({"success": False, "error": type(exc).__name__, "detail": str(exc)[:240]})
    finally:
        ollama_unload(base_url, model)
    return record


def smoke_ollama_embed(base_url: str, model: str) -> dict[str, Any]:
    started = time.perf_counter()
    record: dict[str, Any] = {
        "runtime": "ollama",
        "model": model,
        "kind": "embedding",
        "prompt_sha256": sha256_text(SYNTHETIC_EMBED),
    }
    try:
        payload = _json_request(
            base_url,
            "/api/embed",
            method="POST",
            body={"model": model, "input": SYNTHETIC_EMBED, "keep_alive": "0"},
        )
        embeddings = payload.get("embeddings") or []
        vector = embeddings[0] if embeddings else []
        record.update(
            {
                "success": bool(vector),
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
                "embedding_dimensions": len(vector),
                "embedding_sha256": sha256_text(json.dumps(vector[:8])),
                "load_duration_ns": payload.get("load_duration"),
            }
        )
    except Exception as exc:
        record.update({"success": False, "error": type(exc).__name__, "detail": str(exc)[:240]})
    return record


def lms_estimate(model: str) -> dict[str, Any]:
    completed = subprocess.run(
        ["lms", "load", "--estimate-only", model],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return {
        "return_code": completed.returncode,
        "output": _strip_ansi(((completed.stdout or "") + (completed.stderr or "")).strip())[:2000],
    }


def lms_load(model: str) -> dict[str, Any]:
    completed = subprocess.run(
        ["lms", "load", model, "--ttl", "60", "-y"],
        check=False,
        capture_output=True,
        text=True,
        timeout=180,
    )
    return {
        "return_code": completed.returncode,
        "output": _strip_ansi(((completed.stdout or "") + (completed.stderr or "")).strip())[:2000],
    }


def lms_unload(model: str) -> None:
    subprocess.run(
        ["lms", "unload", model],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )


def smoke_lmstudio_chat(base_url: str, model: str) -> dict[str, Any]:
    record: dict[str, Any] = {
        "runtime": "lm_studio",
        "model": model,
        "kind": "chat",
        "prompt_sha256": sha256_text(SYNTHETIC_CHAT),
        "estimate": lms_estimate(model),
    }
    load_result = lms_load(model)
    record["load"] = load_result
    started = time.perf_counter()
    try:
        if load_result["return_code"] != 0:
            raise RuntimeError(load_result["output"] or "lms_load_failed")
        payload = _json_request(
            base_url,
            "/v1/chat/completions",
            method="POST",
            body={
                "model": model,
                "temperature": 0,
                "max_tokens": 128,
                "messages": [{"role": "user", "content": SYNTHETIC_CHAT}],
            },
        )
        choices = payload.get("choices") or []
        content = ""
        finish_reason = None
        reasoning_tokens = None
        if choices:
            choice = choices[0] or {}
            message = choice.get("message") or {}
            content = str(message.get("content") or "")
            finish_reason = choice.get("finish_reason")
        usage = payload.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        reasoning_tokens = details.get("reasoning_tokens")
        record.update(
            {
                "success": bool(content.strip()),
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
                "output_sha256": sha256_text(content),
                "output_char_count": len(content),
                "contains_ready_token": "ready" in content.lower(),
                "finish_reason": finish_reason,
                "reasoning_tokens": reasoning_tokens,
                "completion_tokens": usage.get("completion_tokens"),
            }
        )
        if not content.strip():
            record["error"] = "empty_chat_content"
    except Exception as exc:
        record.update({"success": False, "error": type(exc).__name__, "detail": str(exc)[:240]})
    finally:
        lms_unload(model)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--skip-lm-studio", action="store_true")
    args = parser.parse_args()
    if not _is_loopback_url(args.lm_studio_url) or not _is_loopback_url(args.ollama_url):
        parser.error("Only loopback endpoints are allowed.")

    available = memory_available_bytes()
    report: dict[str, Any] = {
        "schema_version": 1,
        "started_at_utc": datetime.now(UTC).isoformat(),
        "policy": {
            "downloads": False,
            "loopback_only": True,
            "quality_claim": False,
            "synthetic_prompts_only": True,
        },
        "memory_available_bytes_before": available,
        "records": [],
    }
    if available is not None and available < HEADROOM_BYTES:
        report["stopped"] = "insufficient_memory_headroom"
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "day1_small_model_smoke.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        print("Stopped: available memory is below the 18 GiB headroom reserve.")
        return 2

    jobs = [
        lambda: smoke_ollama_embed(args.ollama_url, "nomic-embed-text:latest"),
        lambda: smoke_ollama_chat(args.ollama_url, "gemma3:4b"),
        lambda: smoke_ollama_chat(args.ollama_url, "qwen3:8b"),
    ]
    if not args.skip_lm_studio:
        jobs.append(lambda: smoke_lmstudio_chat(args.lm_studio_url, "google/gemma-4-e4b"))

    for job in jobs:
        report["records"].append(job())

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["memory_available_bytes_after"] = memory_available_bytes()
    report["success_count"] = sum(1 for item in report["records"] if item.get("success"))
    report["failure_count"] = sum(1 for item in report["records"] if not item.get("success"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / "day1_small_model_smoke.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Smoke report: {path}")
    print(f"success={report['success_count']} failure={report['failure_count']}")
    return 0 if report["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
