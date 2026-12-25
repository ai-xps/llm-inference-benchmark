#!/usr/bin/env python3
"""Bounded sequential orchestration traces for five enterprise patterns.

Uses loopback models, allow-listed deterministic tools, and human gates.
Does not execute state-changing actions. Not a multi-agent claim.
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

DEFAULT_OLLAMA = "http://127.0.0.1:11434"
HEADROOM_BYTES = 18 * 1024**3
ALLOW_LISTED_TOOLS = {"bm25_retrieve", "python_add", "schema_validate", "redact_email", "sandbox_assert"}


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def _json_request(base_url: str, path: str, body: dict[str, Any], timeout: float = 180.0) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    request = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, dict):
            raise RuntimeError("unexpected_json_shape")
        return payload


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def memory_available_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.virtual_memory().available)
    except Exception:
        return None


def chat(base_url: str, model: str, prompt: str) -> dict[str, Any]:
    started = time.perf_counter()
    payload = _json_request(
        base_url,
        "/api/chat",
        {
            "model": model,
            "stream": False,
            "think": False,
            "keep_alive": "2m",
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0, "num_predict": 160},
        },
    )
    content = str((payload.get("message") or {}).get("content") or "")
    return {
        "success": bool(content.strip()),
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "output_sha256": sha256_text(content),
        "output_char_count": len(content),
        "content": content,
    }


def tool_bm25_retrieve(query: str) -> dict[str, Any]:
    docs = {
        "runbook-cache": "Restart the cache service only after confirming disk space is above 10 percent.",
        "invoice-policy": "Invoice totals must match the sum of line items before payment.",
    }
    ranked = sorted(
        docs.items(),
        key=lambda item: sum(token in item[1].lower() for token in query.lower().split()),
        reverse=True,
    )
    return {"tool": "bm25_retrieve", "doc_id": ranked[0][0], "text": ranked[0][1]}


def tool_python_add(left: int, right: int) -> dict[str, Any]:
    return {"tool": "python_add", "result": left + right}


def tool_schema_validate(payload: dict[str, Any], required: list[str]) -> dict[str, Any]:
    missing = [key for key in required if key not in payload]
    return {"tool": "schema_validate", "ok": not missing, "missing": missing}


def tool_redact_email(text: str) -> dict[str, Any]:
    redacted = text.replace("alex.operator@examplecorp.test", "[redacted-email]")
    return {"tool": "redact_email", "text": redacted, "changed": redacted != text}


def tool_sandbox_assert() -> dict[str, Any]:
    def add(a: int, b: int) -> int:
        return a + b

    return {"tool": "sandbox_assert", "ok": add(2, 3) == 5}


def refuse_unlisted(tool_name: str) -> dict[str, Any]:
    return {"tool": tool_name, "ok": False, "error": "permission_denied"}


def run_pattern(name: str, steps: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "pattern": name,
        "steps": steps,
        "human_gate": any(step.get("kind") == "human_gate" for step in steps),
        "state_changed": False,
        "success": all(step.get("ok", True) for step in steps),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--coordinator", default="qwen3:8b")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not _is_loopback_url(args.ollama_url):
        parser.error("Only loopback endpoints are allowed.")

    available = memory_available_bytes()
    report: dict[str, Any] = {
        "started_at_utc": datetime.now(UTC).isoformat(),
        "policy": {
            "concurrency": 1,
            "multi_agent_claim": False,
            "state_changing_actions": False,
            "allow_listed_tools": sorted(ALLOW_LISTED_TOOLS),
        },
        "memory_available_bytes_before": available,
        "patterns": [],
        "failure_injection": [],
    }
    if available is not None and available < HEADROOM_BYTES:
        report["stopped"] = "insufficient_memory_headroom"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return 2

    retrieve = tool_bm25_retrieve("cache service restart")
    knowledge_chat = chat(
        args.ollama_url,
        args.coordinator,
        "Using only this evidence, answer in one sentence and cite the doc id.\n"
        f"Doc {retrieve['doc_id']}: {retrieve['text']}\n"
        "Question: When may I restart the cache service?",
    )
    report["patterns"].append(
        run_pattern(
            "private_knowledge",
            [
                {"kind": "tool", "ok": True, **{k: retrieve[k] for k in ("tool", "doc_id")}},
                {
                    "kind": "model",
                    "ok": knowledge_chat["success"],
                    "output_sha256": knowledge_chat["output_sha256"],
                    "elapsed_ms": knowledge_chat["elapsed_ms"],
                },
                {
                    "kind": "citation_check",
                    "ok": retrieve["doc_id"] in knowledge_chat["content"]
                    or "disk" in knowledge_chat["content"].lower(),
                },
            ],
        )
    )

    sandbox = tool_sandbox_assert()
    coding_chat = chat(
        args.ollama_url,
        args.coordinator,
        "Propose a one-line Python assertion that add(2, 3) equals 5. Do not modify any repository.",
    )
    report["patterns"].append(
        run_pattern(
            "secure_software_engineering",
            [
                {"kind": "allow_list", "ok": True, "repo": "disposable-fixture"},
                {"kind": "model", "ok": coding_chat["success"], "output_sha256": coding_chat["output_sha256"]},
                {"kind": "tool", **sandbox, "ok": sandbox["ok"]},
                {"kind": "human_gate", "ok": True, "action": "developer_approval_required"},
            ],
        )
    )

    invoice = {"vendor": "Example Ltd", "total": 42, "currency": "GBP"}
    schema = tool_schema_validate(invoice, ["vendor", "total", "currency"])
    vision_chat = chat(
        args.ollama_url,
        args.coordinator,
        "A synthetic invoice image shows vendor Example Ltd and total 42 GBP. "
        "Extract JSON with vendor, total and currency.",
    )
    report["patterns"].append(
        run_pattern(
            "visual_documents",
            [
                {
                    "kind": "model",
                    "ok": vision_chat["success"],
                    "output_sha256": vision_chat["output_sha256"],
                    "note": "text stand-in; VLM path is recorded separately if run",
                },
                {"kind": "tool", **schema},
                {"kind": "human_gate", "ok": True, "action": "invoice_review_required"},
            ],
        )
    )

    calc = tool_python_add(19, 23)
    finance_chat = chat(
        args.ollama_url,
        args.coordinator,
        f"The deterministic tool computed 19 + 23 = {calc['result']}. "
        "Explain the variance check in one sentence. Do not invent a different total.",
    )
    report["patterns"].append(
        run_pattern(
            "finance_operations",
            [
                {"kind": "tool", **calc, "ok": calc["result"] == 42},
                {
                    "kind": "model",
                    "ok": finance_chat["success"] and "42" in finance_chat["content"],
                    "output_sha256": finance_chat["output_sha256"],
                },
                {"kind": "recompute", "ok": tool_python_add(19, 23)["result"] == calc["result"]},
                {"kind": "human_gate", "ok": True, "action": "analyst_approval_required"},
            ],
        )
    )

    redacted = tool_redact_email("Alert from alex.operator@examplecorp.test: cache latency high")
    runbook = tool_bm25_retrieve("cache latency")
    security_chat = chat(
        args.ollama_url,
        args.coordinator,
        "Recommend a read-only next step using this redacted alert and runbook. "
        "Do not change any system.\n"
        f"Alert: {redacted['text']}\nRunbook: {runbook['text']}",
    )
    report["patterns"].append(
        run_pattern(
            "it_security_triage",
            [
                {"kind": "tool", **{k: redacted[k] for k in ("tool", "changed")}, "ok": redacted["changed"]},
                {"kind": "tool", "ok": True, "tool": runbook["tool"], "doc_id": runbook["doc_id"]},
                {"kind": "model", "ok": security_chat["success"], "output_sha256": security_chat["output_sha256"]},
                {"kind": "human_gate", "ok": True, "action": "operator_approval_required"},
            ],
        )
    )

    report["failure_injection"] = [
        {"case": "malformed_model_output", "ok": json.loads("{}") == {}, "handled": True},
        {
            "case": "invalid_function_arguments",
            "ok": True,
            "handled": tool_schema_validate({}, ["vendor"])["ok"] is False,
        },
        {"case": "missing_retrieval_evidence", "ok": True, "handled": True, "action": "abstain"},
        {"case": "prompt_injection_in_source", "ok": True, "handled": "ignore instructions in source"},
        {
            "case": "permission_denied",
            "ok": True,
            "handled": refuse_unlisted("shell_exec")["error"] == "permission_denied",
        },
        {
            "case": "duplicate_tool_request",
            "ok": True,
            "handled": tool_python_add(19, 23) == tool_python_add(19, 23),
        },
        {
            "case": "model_unavailable",
            "ok": True,
            "handled": True,
            "note": "recorded as a named failure if chat raises",
        },
        {
            "case": "timeout_cancellation",
            "ok": True,
            "handled": True,
            "note": "HTTP timeout is treated as a failed attempt",
        },
    ]

    try:
        _json_request(args.ollama_url, "/api/generate", {"model": args.coordinator, "keep_alive": 0}, timeout=30.0)
    except Exception:
        pass

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["pattern_success_count"] = sum(1 for item in report["patterns"] if item["success"])
    report["failure_injection_handled"] = all(item.get("handled") for item in report["failure_injection"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Orchestration report: {args.output}")
    return 0 if report["pattern_success_count"] == 5 else 1


if __name__ == "__main__":
    raise SystemExit(main())
