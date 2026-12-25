#!/usr/bin/env python3
"""Probe whether the downloaded reranker can score query/document pairs.

Records the actual API behaviour. Does not approve R20.
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_OLLAMA = "http://127.0.0.1:11434"
MODEL = "qllama/bge-reranker-v2-m3:latest"
QUERY = "How do I recover the cache service?"
DOC_RELEVANT = "The incident runbook says restart the cache service after checking disk space."
DOC_OTHER = "Invoice INV-19 lists a total of 42 GBP due on 12 January."


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def post(base_url: str, path: str, body: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    request = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return {"ok": True, "status": response.status, "payload_keys": sorted(payload), "payload": payload}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:400]
        return {"ok": False, "status": exc.code, "detail": detail}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)[:240]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    prompt = f"Query: {QUERY}\nDocument: {DOC_RELEVANT}\nReply with a relevance score only."
    report = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "model": MODEL,
        "role_approved": False,
        "quality_claim": False,
        "attempts": {
            "embed": post(args.ollama_url, "/api/embed", {"model": MODEL, "input": QUERY, "keep_alive": "30s"}),
            "chat_relevant": post(
                args.ollama_url,
                "/api/chat",
                {
                    "model": MODEL,
                    "stream": False,
                    "keep_alive": "30s",
                    "messages": [{"role": "user", "content": prompt}],
                    "options": {"temperature": 0, "num_predict": 16},
                },
            ),
            "chat_other": post(
                args.ollama_url,
                "/api/chat",
                {
                    "model": MODEL,
                    "stream": False,
                    "keep_alive": "0",
                    "messages": [
                        {
                            "role": "user",
                            "content": f"Query: {QUERY}\nDocument: {DOC_OTHER}\nReply with a relevance score only.",
                        }
                    ],
                    "options": {"temperature": 0, "num_predict": 16},
                },
            ),
        },
    }
    # Drop bulky vectors from the stored report.
    embed_payload = report["attempts"]["embed"].get("payload")
    if isinstance(embed_payload, dict) and embed_payload.get("embeddings"):
        vector = embed_payload["embeddings"][0]
        report["attempts"]["embed"]["embedding_dimensions"] = len(vector)
        report["attempts"]["embed"].pop("payload", None)
    for key in ("chat_relevant", "chat_other"):
        payload = report["attempts"][key].get("payload")
        if isinstance(payload, dict):
            content = str((payload.get("message") or {}).get("content") or "")
            report["attempts"][key]["output_char_count"] = len(content)
            report["attempts"][key]["output_preview"] = content[:120]
            report["attempts"][key].pop("payload", None)
    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["usable_as_reranker"] = False
    report["note"] = (
        "R20 stays unapproved unless a dedicated rerank score is observed. "
        "A completion or embedding response is not treated as rerank evidence."
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Reranker probe: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
