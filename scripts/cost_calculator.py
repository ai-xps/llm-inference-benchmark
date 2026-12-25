#!/usr/bin/env python3
"""Transparent local-versus-cloud cost calculator.

Cloud prices must come from a dated official sheet. Local electricity cost stays
null unless the operator supplies a measured kWh figure and tariff.
This tool does not claim savings.
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Official OpenAI Standard short-context prices fetched 25 December 2026 from
# https://developers.openai.com/api/docs/pricing
PRICE_SHEET = {
    "source_url": "https://developers.openai.com/api/docs/pricing",
    "fetched_on": "2026-12-25",
    "currency": "USD",
    "unit": "per_1m_tokens",
    "models": {
        "gpt-6-luna": {"input": 0.10, "output": 0.50, "cached_input": 0.01},
        "gpt-4.1-mini": {"input": 0.40, "output": 1.60, "cached_input": 0.10},
        "gpt-4.1": {"input": 2.00, "output": 8.00, "cached_input": 0.50},
    },
}


def cloud_cost(model: str, input_tokens: int, output_tokens: int) -> dict[str, Any]:
    prices = PRICE_SHEET["models"][model]
    input_cost = input_tokens / 1_000_000 * prices["input"]
    output_cost = output_tokens / 1_000_000 * prices["output"]
    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_cost_usd": round(input_cost, 6),
        "output_cost_usd": round(output_cost, 6),
        "total_cost_usd": round(input_cost + output_cost, 6),
    }


def local_cost(kwh: float | None, tariff_gbp_per_kwh: float | None) -> dict[str, Any]:
    if kwh is None or tariff_gbp_per_kwh is None:
        return {
            "kwh": kwh,
            "tariff_gbp_per_kwh": tariff_gbp_per_kwh,
            "electricity_cost_gbp": None,
            "note": "Local electricity cost is null until measured kWh and the operator tariff are supplied.",
        }
    return {
        "kwh": kwh,
        "tariff_gbp_per_kwh": tariff_gbp_per_kwh,
        "electricity_cost_gbp": round(kwh * tariff_gbp_per_kwh, 6),
        "note": "Marginal electricity only. Hardware is already owned. Support time is excluded.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="gpt-6-luna", choices=sorted(PRICE_SHEET["models"]))
    parser.add_argument("--input-tokens", type=int, default=2000)
    parser.add_argument("--output-tokens", type=int, default=128)
    parser.add_argument("--kwh", type=float)
    parser.add_argument("--tariff-gbp-per-kwh", type=float)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "price_sheet": PRICE_SHEET,
        "cloud": cloud_cost(args.model, args.input_tokens, args.output_tokens),
        "local": local_cost(args.kwh, args.tariff_gbp_per_kwh),
        "savings_claim": False,
        "quality_parity_required_before_savings": True,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Cost report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
