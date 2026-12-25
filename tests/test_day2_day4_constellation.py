import json
import unittest
from pathlib import Path

import yaml
from scripts.cost_calculator import PRICE_SHEET, cloud_cost, local_cost
from scripts.download_approved_constellation_models import is_blocked
from scripts.run_day2_specialist_bakeoff import bm25_scores, extract_json_object, retrieval_metrics, score_chat
from scripts.run_scenario_contract_smoke import evaluate, parse_scenarios

ROOT = Path(__file__).resolve().parents[1]


class ConstellationDay2Day4Tests(unittest.TestCase):
    def test_download_plan_blocks_cloud_and_120b(self):
        self.assertTrue(is_blocked("qwen3:8b-cloud"))
        self.assertTrue(is_blocked("gpt-oss:120b"))
        self.assertFalse(is_blocked("qwen3-embedding:0.6b"))

    def test_scenario_catalogue_contract(self):
        markdown = (ROOT / "docs/100_ENTERPRISE_SCENARIOS.md").read_text(encoding="utf-8")
        scenarios = parse_scenarios(markdown)
        report = evaluate(scenarios)
        self.assertEqual(len(scenarios), 100)
        self.assertTrue(report["passed"], report["findings"])
        self.assertFalse(report["quality_claim"])

    def test_json_and_chat_scoring(self):
        parsed = extract_json_object('prefix {"intent":"extract","field":"total"}')
        self.assertEqual(parsed["field"], "total")
        fixtures = {
            "coordinator_json": {"required_keys": ["intent", "field"]},
            "analyst": {"must_include": ["Bob", "receipt"]},
        }
        self.assertTrue(score_chat("coordinator", '{"intent":"extract","field":"total"}', fixtures)["pass"])
        self.assertTrue(score_chat("analyst", "Bob needs a receipt because 80 GBP is over 50.", fixtures)["pass"])

    def test_bm25_prefers_invoice_doc(self):
        docs = [
            {"id": "d1", "text": "restart the cache service after checking disk space"},
            {"id": "d2", "text": "Invoice INV-19 lists a total of 42 GBP"},
        ]
        ranked = bm25_scores("invoice total", docs)
        self.assertEqual(ranked[0][0], "d2")
        self.assertTrue(retrieval_metrics(["d2", "d1"], "d2")["hit_at_1"])

    def test_cost_calculator_does_not_claim_savings(self):
        cloud = cloud_cost("gpt-6-luna", 2000, 128)
        self.assertGreater(cloud["total_cost_usd"], 0)
        local = local_cost(None, None)
        self.assertIsNone(local["electricity_cost_gbp"])
        self.assertEqual(PRICE_SHEET["fetched_on"], "2026-12-25")
        self.assertIn("gpt-4.1", PRICE_SHEET["models"])

    def test_day3_subset_has_thirty_ids(self):
        payload = yaml.safe_load((ROOT / "research/day3_model_backed_scenarios.yaml").read_text(encoding="utf-8"))
        ids = [item["id"] for item in payload["scenarios"]]
        self.assertEqual(len(ids), 30)
        self.assertEqual(len(set(ids)), 30)
        json.dumps(payload)


if __name__ == "__main__":
    unittest.main()
