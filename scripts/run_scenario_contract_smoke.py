#!/usr/bin/env python3
"""Deterministic contract smoke over the 100 enterprise scenario catalogue.

This checks IDs, chains, human gates and high-impact restrictions.
It does not run models and is not a quality result.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROW_RE = re.compile(
    r"^\| (S\d{3}) \| ([^|]+) \| `([^`]+)` \| \*\*([^*]+)\*\* \| ([^|]+) \|$"
)
HIGH_IMPACT = {"S030", "S040", "S050", "S080", "S090"}


def parse_scenarios(markdown: str) -> list[dict[str, Any]]:
    scenarios = []
    for line in markdown.splitlines():
        match = ROW_RE.match(line.strip())
        if not match:
            continue
        scenario_id, title, chain, forecast, evidence = match.groups()
        scenarios.append(
            {
                "id": scenario_id,
                "title": title.strip(),
                "chain": chain.strip(),
                "forecast": forecast.strip(),
                "evidence_required": evidence.strip(),
            }
        )
    return scenarios


def evaluate(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    ids = [item["id"] for item in scenarios]
    expected = [f"S{index:03d}" for index in range(1, 101)]
    findings = []
    if ids != expected:
        findings.append({"check": "id_sequence", "ok": False, "detail": f"found {len(ids)} ids"})
    else:
        findings.append({"check": "id_sequence", "ok": True, "detail": "S001-S100 present in order"})

    missing_chain = [item["id"] for item in scenarios if not item["chain"]]
    findings.append(
        {
            "check": "chain_present",
            "ok": not missing_chain,
            "detail": missing_chain or "every scenario has a chain",
        }
    )

    high_impact_failures = []
    for item in scenarios:
        if item["id"] in HIGH_IMPACT and "H" not in item["chain"] and "human" not in item["evidence_required"].lower():
            high_impact_failures.append(item["id"])
        if item["id"] == "S050" and "no model execution" not in item["chain"]:
            high_impact_failures.append("S050_missing_no_model_execution")
        if item["id"] == "S090" and "model restricted" not in item["chain"]:
            high_impact_failures.append("S090_missing_restriction")
    findings.append(
        {
            "check": "high_impact_human_gate",
            "ok": not high_impact_failures,
            "detail": high_impact_failures or "high-impact scenarios keep a human gate",
        }
    )
    return {
        "scenario_count": len(scenarios),
        "findings": findings,
        "passed": all(item["ok"] for item in findings),
        "quality_claim": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalogue",
        type=Path,
        default=Path("docs/100_ENTERPRISE_SCENARIOS.md"),
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    scenarios = parse_scenarios(args.catalogue.read_text(encoding="utf-8"))
    report = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "catalogue": str(args.catalogue),
        "scenarios": scenarios,
        **evaluate(scenarios),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Scenario smoke: {args.output} passed={report['passed']} count={report['scenario_count']}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
