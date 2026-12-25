#!/usr/bin/env python3
"""Read-only local inventory for LM Studio and Ollama.

Queries only loopback endpoints and read-only CLI inventory commands.
Never downloads, loads, unloads, invokes models, or captures prompt/output data.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_LM_STUDIO = "http://127.0.0.1:1234"
DEFAULT_OLLAMA = "http://127.0.0.1:11434"
TIMEOUT_SECONDS = 3.0


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {
        "localhost", "127.0.0.1", "::1"
    }


def _get_json(base_url: str, path: str, token: str | None = None) -> tuple[dict[str, Any] | None, str | None]:
    if not _is_loopback_url(base_url):
        return None, "refused_non_loopback_endpoint"
    headers = {"Accept": "application/json", "User-Agent": "ai-xps-local-model-inventory/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(base_url.rstrip("/") + path, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            if response.status != 200:
                return None, f"http_status_{response.status}"
            payload = json.loads(response.read().decode("utf-8"))
            if isinstance(payload, dict):
                return payload, None
            return None, "unexpected_json_shape"
    except urllib.error.HTTPError as exc:
        return None, f"http_status_{exc.code}"
    except urllib.error.URLError:
        return None, "endpoint_unavailable"
    except (TimeoutError, json.JSONDecodeError, UnicodeDecodeError):
        return None, "timeout_or_invalid_json"


def classify_role_hypotheses(model: dict[str, Any]) -> list[str]:
    """Name/metadata heuristics only; never treat these as capability proof."""
    searchable = " ".join(
        str(model.get(key, ""))
        for key in ("id", "name", "key", "display_name", "family", "architecture", "type")
    ).lower()
    roles: list[str] = []
    if any(token in searchable for token in ("embed", "bge-m3", "nomic-embed")):
        roles.append("retrieval_embeddings")
    if any(token in searchable for token in ("rerank", "ranker")):
        roles.append("retrieval_reranking_candidate")
    if any(token in searchable for token in ("coder", "code", "devstral", "starcoder")):
        roles.append("software_engineering")
    if any(token in searchable for token in ("vision", "-vl", "vl-", "vlm", "gemma4", "minicpm")):
        roles.append("vision_or_multimodal_candidate")
    if any(token in searchable for token in ("audio", "whisper", "speech", "tts")):
        roles.append("audio_service_candidate")
    if any(token in searchable for token in ("reason", "deepseek", "qwq", "qwen4")):
        roles.append("reasoning_candidate")
    if not roles and any(token in searchable for token in ("granite", "functiongemma", "function")):
        roles.append("structured_extraction_or_tool_routing_candidate")
    if not roles and not any(token in searchable for token in ("embedding", "decision")):
        roles.append("general_assistant_candidate")
    return roles


def parse_ollama_tags(payload: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for item in payload.get("models", []):
        if not isinstance(item, dict):
            continue
        details = item.get("details") or {}
        entry = {
            "runtime": "ollama",
            "id": item.get("name") or item.get("model"),
            "name": item.get("name"),
            "size_bytes": item.get("size"),
            "digest": item.get("digest"),
            "modified_at": item.get("modified_at"),
            "format": details.get("format"),
            "family": details.get("family"),
            "families": details.get("families"),
            "parameter_size": details.get("parameter_size"),
            "quantization": details.get("quantization_level"),
            "local_state": "installed_on_disk",
        }
        entry["role_hypotheses"] = classify_role_hypotheses(entry)
        result.append(entry)
    return result


def parse_ollama_running(payload: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for item in payload.get("models", []):
        if not isinstance(item, dict):
            continue
        details = item.get("details") or {}
        result.append({
            "runtime": "ollama",
            "id": item.get("name") or item.get("model"),
            "size_bytes": item.get("size"),
            "digest": item.get("digest"),
            "quantization": details.get("quantization_level"),
            "expires_at": item.get("expires_at"),
            "context_length": item.get("context_length"),
            "loaded_state": "loaded_in_memory",
        })
    return result


def parse_lmstudio_models(payload: dict[str, Any], endpoint: str) -> list[dict[str, Any]]:
    raw = payload.get("models")
    if not isinstance(raw, list):
        raw = payload.get("data", [])
    result = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        quant = item.get("quantization")
        if isinstance(quant, dict):
            quant_name = quant.get("name")
            bits = quant.get("bits_per_weight")
        else:
            quant_name = quant or item.get("compatibility_type")
            bits = None
        loaded_instances = item.get("loaded_instances") or []
        entry = {
            "runtime": "lm_studio",
            "inventory_endpoint": endpoint,
            "id": item.get("key") or item.get("id"),
            "name": item.get("display_name") or item.get("id"),
            "publisher": item.get("publisher"),
            "type": item.get("type"),
            "architecture": item.get("architecture") or item.get("arch"),
            "format": item.get("compatibility_type"),
            "quantization": quant_name,
            "bits_per_weight": bits,
            "size_bytes": item.get("size_bytes"),
            "parameter_size": item.get("params_string"),
            "max_context_length": item.get("max_context_length"),
            "state": item.get("state"),
            "loaded_instances": loaded_instances,
            "local_state": "installed_or_catalogued_locally",
        }
        entry["role_hypotheses"] = classify_role_hypotheses(entry)
        result.append(entry)
    return result


def _run_read_only(command: list[str]) -> dict[str, Any]:
    if shutil.which(command[0]) is None:
        return {"available": False, "reason": "command_not_found"}
    try:
        completed = subprocess.run(
            command, check=False, capture_output=True, text=True, timeout=10
        )
        return {
            "available": completed.returncode == 0,
            "return_code": completed.returncode,
            "output": (completed.stdout or completed.stderr).strip()[:12000],
        }
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "command_timeout"}
    except OSError as exc:
        return {"available": False, "reason": f"command_error:{type(exc).__name__}"}


def discover_lm_studio(base_url: str) -> dict[str, Any]:
    token = os.environ.get("LM_API_TOKEN")
    attempts = [
        ("/api/v1/models", "native_v1"),
        ("/api/v0/models", "native_v0_fallback"),
        ("/v1/models", "openai_compat_fallback"),
    ]
    last_error = "api_unavailable"
    for path, endpoint in attempts:
        payload, error = _get_json(base_url, path, token)
        if payload is not None:
            models = parse_lmstudio_models(payload, endpoint)
            return {
                "status": "api_available",
                "endpoint": endpoint,
                "version": None,
                "models": models,
                "loaded_models": [
                    model for model in models
                    if model.get("state") == "loaded" or model.get("loaded_instances")
                ],
            }
        last_error = error or last_error
    cli = {
        "list_models": _run_read_only(["lms", "ls"]),
        "loaded_models": _run_read_only(["lms", "ps"]),
        "version": _run_read_only(["lms", "--version"]),
    }
    return {
        "status": "cli_only" if cli["list_models"]["available"] else "not_detected",
        "reason": last_error,
        "cli": cli,
        "models": [],
        "loaded_models": [],
    }


def discover_ollama(base_url: str) -> dict[str, Any]:
    tags, tags_error = _get_json(base_url, "/api/tags")
    running, running_error = _get_json(base_url, "/api/ps")
    version, version_error = _get_json(base_url, "/api/version")
    if tags is not None:
        return {
            "status": "api_available",
            "version": (version or {}).get("version"),
            "version_error": version_error,
            "models": parse_ollama_tags(tags),
            "loaded_models": parse_ollama_running(running) if running is not None else [],
            "running_inventory_error": running_error,
        }
    cli = {
        "list_models": _run_read_only(["ollama", "list"]),
        "version": _run_read_only(["ollama", "--version"]),
    }
    return {
        "status": "cli_only" if cli["list_models"]["available"] else "not_detected",
        "reason": tags_error,
        "cli": cli,
        "models": [],
        "loaded_models": [],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Local Model Runtime Inventory",
        "",
        f"Discovered: {report['discovered_at_utc']}",
        "",
        "> Read-only inventory. No model was downloaded, loaded, unloaded, or invoked.",
        "",
    ]
    for runtime_name in ("lm_studio", "ollama"):
        runtime = report["runtimes"][runtime_name]
        lines += [f"## {runtime_name.replace('_', ' ').title()}", "", f"Status: **{runtime['status']}**", ""]
        if runtime.get("version"):
            lines.extend([f"Version: {runtime['version']}", ""])
        models = runtime.get("models") or []
        if models:
            lines += [
                "| Model ID | Type / format | Quantisation | Size (GiB) | State | Role hypotheses |",
                "|---|---|---|---:|---|---|",
            ]
            for model in models:
                size = model.get("size_bytes")
                size_gib = f"{size / (1024**3):.2f}" if isinstance(size, (int, float)) else "—"
                model_type = model.get("type") or model.get("format") or model.get("family") or "—"
                quant = model.get("quantization") or "—"
                state = model.get("state") or model.get("local_state") or "—"
                roles = ", ".join(model.get("role_hypotheses") or [])
                identifier = str(model.get("id") or "unknown").replace("|", "\\|")
                lines.append(f"| {identifier} | {model_type} | {quant} | {size_gib} | {state} | {roles} |")
        else:
            lines.append(
                "No model records returned by the local API. Check whether the service "
                "is installed/running and whether its CLI is available."
            )
        lines.append("")
    lines += [
        "## Interpretation",
        "",
        (
            "Role hypotheses are name/metadata heuristics only. Promote a model to an "
            "approved role only after checking its exact model card, licence, modality, "
            "runtime, prompt format, memory profile, tool behaviour and task evaluation."
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--output-dir", type=Path, help="Optional directory for JSON and Markdown reports")
    args = parser.parse_args()

    if not _is_loopback_url(args.lm_studio_url) or not _is_loopback_url(args.ollama_url):
        parser.error("Only http://localhost, http://127.0.0.1 and http://[::1] endpoints are allowed.")

    report = {
        "schema_version": 1,
        "discovered_at_utc": datetime.now(UTC).isoformat(),
        "host": "local_loopback_only",
        "policy": {
            "read_only": True,
            "downloads": False,
            "load_unload": False,
            "inference": False,
            "prompt_capture": False,
            "api_tokens_captured": False,
        },
        "runtimes": {
            "lm_studio": discover_lm_studio(args.lm_studio_url),
            "ollama": discover_ollama(args.ollama_url),
        },
    }
    markdown = render_markdown(report)
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        json_path = args.output_dir / "local_model_inventory.json"
        markdown_path = args.output_dir / "local_model_inventory.md"
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        markdown_path.write_text(markdown, encoding="utf-8")
        print(f"JSON report: {json_path}")
        print(f"Markdown report: {markdown_path}")
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
