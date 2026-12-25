#!/usr/bin/env python3
"""Build a Day-1 constellation shortlist from a local inventory snapshot.

This script is offline. It does not query runtimes, download models, or run
inference. Role matches are candidate mappings only; they are not approvals.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

SHORTLIST_CAPS = {
    "coordinator": 2,
    "analyst": 3,
    "coder": 3,
    "vision": 3,
    "embedding": 3,
}

ROLE_BUCKETS = {
    "R01_fast_intent_classifier": "coordinator",
    "R02_sensitivity_triage": "coordinator",
    "R03_general_coordinator": "coordinator",
    "R04_structured_extractor": "coordinator",
    "R05_general_assistant": "analyst",
    "R06_deep_analyst": "analyst",
    "R07_independent_critic": "analyst",
    "R08_long_context_analyst": "analyst",
    "R09_coding_specialist": "coder",
    "R10_senior_coding_specialist": "coder",
    "R11_code_security_reviewer": "coder",
    "R12_sql_data_analyst": "coder",
    "R13_numeric_reasoning": "analyst",
    "R14_visual_document_analyst": "vision",
    "R15_lightweight_vision_triage": "vision",
    "R16_large_multimodal_analyst": "vision",
    "R17_video_summariser": "vision",
    "R18_embedding_specialist": "embedding",
    "R19_code_document_retrieval": "embedding",
    "R20_reranker": "embedding",
    "R21_multilingual_translator": "analyst",
    "R22_knowledge_graph_extractor": "coordinator",
    "R23_workflow_planner": "analyst",
    "R24_tool_call_specialist": "coordinator",
}


def normalize_id(value: str) -> str:
    text = value.lower().replace("/", "-").replace(":", "-").replace("_", "-")
    text = text.replace(".", "")
    return re.sub(r"[^a-z0-9-]+", "", text)


def candidate_aliases(candidate: str) -> set[str]:
    raw = normalize_id(candidate)
    aliases = {raw, raw.replace("-", "")}
    aliases.add(raw.replace("gemma4", "gemma-4"))
    aliases.add(raw.replace("qwen38", "qwen38"))
    if raw.endswith("-latest"):
        aliases.add(raw[: -len("-latest")])
    return {alias for alias in aliases if alias}


def inventory_aliases(model: dict[str, Any]) -> set[str]:
    values = [str(model.get("id") or ""), str(model.get("name") or "")]
    aliases: set[str] = set()
    for value in values:
        if not value:
            continue
        aliases.update(candidate_aliases(value))
        aliases.add(normalize_id(value).replace("qwen-qwen", "qwen"))
    return aliases


def model_matches_candidate(model: dict[str, Any], candidate: str) -> bool:
    model_id = str(model.get("id") or "")
    if model_id == candidate:
        return True
    model_aliases = inventory_aliases(model)
    wanted = candidate_aliases(candidate)
    if model_aliases & wanted:
        return True
    compact_model = normalize_id(model_id).replace("-", "")
    compact_candidate = normalize_id(candidate).replace("-", "")
    return bool(
        compact_candidate
        and len(compact_candidate) >= 8
        and compact_candidate in compact_model
    )


def collect_installed_models(inventory: dict[str, Any]) -> list[dict[str, Any]]:
    models: list[dict[str, Any]] = []
    for runtime_name in ("lm_studio", "ollama"):
        runtime = inventory.get("runtimes", {}).get(runtime_name, {})
        for model in runtime.get("models") or []:
            entry = dict(model)
            entry["runtime"] = runtime_name
            models.append(entry)
    return models


def match_role(role: dict[str, Any], models: list[dict[str, Any]]) -> dict[str, Any]:
    matched = []
    unmatched_candidates = []
    for candidate in role.get("candidates") or []:
        hits = [model for model in models if model_matches_candidate(model, str(candidate))]
        if hits:
            for hit in hits:
                matched.append(
                    {
                        "candidate": candidate,
                        "runtime": hit.get("runtime"),
                        "id": hit.get("id"),
                        "size_bytes": hit.get("size_bytes"),
                        "format": hit.get("format"),
                        "quantization": hit.get("quantization"),
                        "vision": hit.get("vision"),
                        "role_status": "installed_candidate_untested",
                    }
                )
        else:
            unmatched_candidates.append(candidate)
    substitutes = []
    seen_substitutes: set[tuple[str, str]] = set()
    role_id = str(role.get("id") or "")
    if not matched and role_id != "R20_reranker":
        bucket = ROLE_BUCKETS.get(role_id, "other")
        for preferred in PREFERRED_SHORTLIST.get(bucket, []):
            for model in models:
                key = (str(model.get("runtime")), str(model.get("id")))
                if key in seen_substitutes:
                    continue
                if model_matches_candidate(model, preferred) or str(model.get("id")) == preferred:
                    seen_substitutes.add(key)
                    substitutes.append(
                        {
                            "runtime": model.get("runtime"),
                            "id": model.get("id"),
                            "reason": "installed_substitute_not_in_registry_candidates",
                            "role_status": "installed_candidate_untested",
                        }
                    )
                    break
    coverage = "installed_untested" if matched else (
        "installed_substitute_untested" if substitutes else "no_installed_candidate"
    )
    return {
        "role_id": role.get("id"),
        "purpose": role.get("purpose"),
        "bucket": ROLE_BUCKETS.get(str(role.get("id")), "other"),
        "matched_installed": matched,
        "installed_substitutes": substitutes,
        "unmatched_registry_candidates": unmatched_candidates,
        "coverage": coverage,
        "approval": "not_approved",
    }


PREFERRED_SHORTLIST = {
    "coordinator": ["qwen3:8b", "google/gemma-4-e4b", "gemma4:e4b", "gemma3:4b"],
    "analyst": ["qwen/qwen3.8-27b", "qwen3.8:27b", "qwen3:32b", "deepseek-r1:14b", "gpt-oss:20b"],
    "coder": ["qwen/qwen3-coder-next", "qwen3-coder-next", "qwen2.5-coder:32b"],
    "vision": ["google/gemma-4-e4b", "qwen/qwen3-vl-8b", "qwen/qwen3.8-27b", "inkling-2-mini:latest"],
    "embedding": [
        "nomic-embed-text:latest",
        "text-embedding-nomic-embed-text-v1.5",
        "qwen3-embedding:0.6b",
        "bge-m3",
    ],
}


def pick_shortlist(models: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Prefer named installed candidates, then fill remaining slots by size."""

    def sized(model: dict[str, Any]) -> float:
        size = model.get("size_bytes")
        return float(size) if isinstance(size, (int, float)) else 0.0

    usable = [
        model
        for model in models
        if "media_generation_not_chat" not in (model.get("role_hypotheses") or [])
        and model.get("type") != "embedding"
        and "retrieval_embeddings" not in (model.get("role_hypotheses") or [])
    ]
    embeddings = [
        model
        for model in models
        if model.get("type") == "embedding" or "retrieval_embeddings" in (model.get("role_hypotheses") or [])
    ]
    pools = {
        "coordinator": [model for model in usable if sized(model) <= 8 * 1024**3],
        "analyst": [model for model in usable if sized(model) > 8 * 1024**3],
        "coder": [
            model
            for model in usable
            if "software_engineering" in (model.get("role_hypotheses") or [])
            or "coder" in str(model.get("id") or "").lower()
        ],
        "vision": [
            model
            for model in usable
            if model.get("vision") is True
            or "vision_or_multimodal_candidate" in (model.get("role_hypotheses") or [])
        ],
        "embedding": embeddings,
    }

    selected: dict[str, list[dict[str, Any]]] = {}
    for bucket, pool in pools.items():
        chosen: list[dict[str, Any]] = []
        for preferred in PREFERRED_SHORTLIST[bucket]:
            for model in pool:
                if model in chosen:
                    continue
                if model_matches_candidate(model, preferred) or str(model.get("id")) == preferred:
                    chosen.append(model)
                    break
            if len(chosen) >= SHORTLIST_CAPS[bucket]:
                break
        if len(chosen) < SHORTLIST_CAPS[bucket]:
            for model in sorted(pool, key=sized):
                if model not in chosen:
                    chosen.append(model)
                if len(chosen) >= SHORTLIST_CAPS[bucket]:
                    break
        selected[bucket] = chosen[: SHORTLIST_CAPS[bucket]]
    return selected


def compact_model(model: dict[str, Any]) -> dict[str, Any]:
    size = model.get("size_bytes")
    return {
        "runtime": model.get("runtime"),
        "id": model.get("id"),
        "size_gib": round(size / (1024**3), 2) if isinstance(size, (int, float)) else None,
        "format": model.get("format"),
        "quantization": model.get("quantization"),
        "vision": model.get("vision"),
        "license_name": model.get("license_name"),
        "role_hypotheses": model.get("role_hypotheses"),
        "status": "installed_untested",
    }


def build_report(inventory: dict[str, Any], registry: dict[str, Any]) -> dict[str, Any]:
    models = collect_installed_models(inventory)
    roles = [match_role(role, models) for role in registry.get("profiles") or []]
    shortlist = pick_shortlist(models)
    missing_roles = [role["role_id"] for role in roles if role["coverage"] == "no_installed_candidate"]
    return {
        "schema_version": 1,
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "inventory_discovered_at_utc": inventory.get("discovered_at_utc"),
        "approval_policy": "no_role_is_approved_without_load_smoke_and_task_evaluation",
        "installed_model_count": len(models),
        "roles": roles,
        "missing_roles": missing_roles,
        "campaign_shortlist": {
            bucket: [compact_model(model) for model in items] for bucket, items in shortlist.items()
        },
        "duplicate_runtime_copies": inventory.get("duplicate_runtime_copies") or [],
        "download_gate": {
            "downloads_executed": False,
            "requires_explicit_operator_approval": True,
            "priority_if_approved": [
                "qwen3-embedding:0.6b",
                "bge-m3",
                "granite4:3b",
            ],
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Day 1 constellation shortlist",
        "",
        f"Generated: {report['generated_at_utc']}",
        "",
        "Installed models are candidates only. No role is approved.",
        "",
        f"Installed model records: {report['installed_model_count']}",
        f"Roles with no installed candidate: {', '.join(report['missing_roles']) or 'none'}",
        "",
        "## Campaign shortlist",
        "",
    ]
    for bucket, models in report["campaign_shortlist"].items():
        lines += [f"### {bucket}", ""]
        if not models:
            lines.append("No installed candidate.")
            lines.append("")
            continue
        lines += ["| Runtime | Model | Size (GiB) | Format | Status |", "|---|---|---:|---|---|"]
        for model in models:
            lines.append(
                f"| {model.get('runtime')} | {model.get('id')} | {model.get('size_gib')} | "
                f"{model.get('format') or '—'} | {model.get('status')} |"
            )
        lines.append("")
    lines += ["## Role coverage", "", "| Role | Coverage | Installed matches |", "|---|---|---|"]
    for role in report["roles"]:
        matches = ", ".join(
            f"{item['runtime']}:{item['id']}" for item in role.get("matched_installed") or []
        )
        substitutes = ", ".join(
            f"{item['runtime']}:{item['id']}" for item in role.get("installed_substitutes") or []
        )
        shown = matches or (f"substitute: {substitutes}" if substitutes else "—")
        lines.append(f"| {role['role_id']} | {role['coverage']} | {shown} |")
    lines += [
        "",
        "## Download gate",
        "",
        "No download was executed. Priority candidates if later approved: "
        + ", ".join(report["download_gate"]["priority_if_approved"]),
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("research/model_constellation_registry.yaml"),
    )
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    registry = yaml.safe_load(args.registry.read_text(encoding="utf-8"))
    report = build_report(inventory, registry)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "day1_constellation_shortlist.json"
    markdown_path = args.output_dir / "day1_constellation_shortlist.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    print(f"JSON report: {json_path}")
    print(f"Markdown report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
