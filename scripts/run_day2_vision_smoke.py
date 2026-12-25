#!/usr/bin/env python3
"""Bounded vision smoke on installed LM Studio VLMs using a synthetic invoice PNG.

Not a document-quality score. Unloads each model after the request.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import struct
import subprocess
import time
import urllib.parse
import urllib.request
import zlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_LM_STUDIO = "http://127.0.0.1:1234"
HEADROOM_BYTES = 18 * 1024**3
MODELS = ["google/gemma-4-e4b", "qwen/qwen3-vl-8b", "qwen/qwen3.8-27b"]


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def memory_available_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.virtual_memory().available)
    except Exception:
        return None


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_invoice_png(path: Path) -> bytes:
    """Write a tiny RGB PNG with no font rendering; pixels encode a simple invoice card."""
    width, height = 320, 160
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            if 20 <= x <= 300 and 20 <= y <= 140:
                # dark band near the top, lighter body
                if y < 50:
                    row.extend((20, 40, 80))
                elif 70 <= y <= 90 and 40 <= x <= 180:
                    row.extend((10, 10, 10))
                else:
                    row.extend((245, 245, 240))
            else:
                row.extend((255, 255, 255))
        rows.append(bytes(row))
    raw = b"".join(rows)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 9))
    png += _chunk(b"IEND", b"")
    path.write_bytes(png)
    return png


def lms_load(model: str) -> int:
    completed = subprocess.run(
        ["lms", "load", model, "--ttl", "120", "-y"],
        check=False,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return completed.returncode


def lms_unload(model: str) -> None:
    subprocess.run(["lms", "unload", model], check=False, capture_output=True, text=True, timeout=60)


def vision_chat(base_url: str, model: str, png: bytes, max_tokens: int = 128) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
    started = time.perf_counter()
    request = urllib.request.Request(
        base_url.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(
            {
                "model": model,
                "temperature": 0,
                "max_tokens": max_tokens,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "This is a synthetic invoice card. Reply with JSON containing "
                                    "keys vendor, total, currency. If unreadable, set vendor to unknown."
                                ),
                            },
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    }
                ],
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        payload = json.loads(response.read().decode("utf-8"))
    choices = payload.get("choices") or []
    content = ""
    if choices:
        content = str(((choices[0] or {}).get("message") or {}).get("content") or "")
    return {
        "success": bool(content.strip()),
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "output_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "output_char_count": len(content),
        "contains_unknown_or_json": ("unknown" in content.lower()) or ("{" in content),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-tokens", type=int, default=128)
    parser.add_argument("--only-model", action="append", default=[])
    parser.add_argument("--report-name", default="day2_vision_smoke.json")
    args = parser.parse_args()
    if not _is_loopback_url(args.lm_studio_url):
        parser.error("Only loopback endpoints are allowed.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    png_path = args.output_dir / "synthetic_invoice_card.png"
    png = write_invoice_png(png_path)
    report: dict[str, Any] = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "quality_claim": False,
        "image_sha256": sha256_bytes(png),
        "image_note": "Synthetic colour card without rendered invoice text. Tests VLM request path, not OCR accuracy.",
        "memory_available_bytes_before": memory_available_bytes(),
        "max_tokens": args.max_tokens,
        "records": [],
    }
    available = report["memory_available_bytes_before"]
    if available is not None and available < HEADROOM_BYTES:
        report["stopped"] = "insufficient_memory_headroom"
        (args.output_dir / args.report_name).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return 2

    models = args.only_model or MODELS
    for model in models:
        record: dict[str, Any] = {"runtime": "lm_studio", "model": model}
        try:
            load_code = lms_load(model)
            record["load_return_code"] = load_code
            if load_code != 0:
                raise RuntimeError("lms_load_failed")
            record.update(vision_chat(args.lm_studio_url, model, png, max_tokens=args.max_tokens))
        except Exception as exc:
            record.update({"success": False, "error": type(exc).__name__, "detail": str(exc)[:240]})
        finally:
            lms_unload(model)
        report["records"].append(record)
        print(f"Vision {model} success={record.get('success')}", flush=True)

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["success_count"] = sum(1 for item in report["records"] if item.get("success"))
    (args.output_dir / args.report_name).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Vision smoke: {args.output_dir / args.report_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
