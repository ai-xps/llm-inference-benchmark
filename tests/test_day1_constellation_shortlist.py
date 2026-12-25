import unittest

from scripts.build_day1_constellation_shortlist import (
    build_report,
    match_role,
    model_matches_candidate,
    pick_shortlist,
)
from scripts.discover_local_model_runtimes import (
    classify_role_hypotheses,
    enrich_ollama_model,
    find_duplicate_runtime_copies,
    parse_lmstudio_models,
)


class Day1ShortlistTests(unittest.TestCase):
    def test_lm_studio_parser_keeps_format_and_vision(self):
        models = parse_lmstudio_models(
            {
                "models": [
                    {
                        "key": "qwen/qwen3.8-27b",
                        "display_name": "Qwen3.8 27B",
                        "type": "llm",
                        "architecture": "qwen3_5",
                        "format": "mlx",
                        "quantization": {"name": "4bit", "bits_per_weight": 4},
                        "size_bytes": 16081678492,
                        "capabilities": {"vision": True, "trained_for_tool_use": True},
                        "loaded_instances": [],
                    }
                ]
            },
            "native_v1",
        )
        self.assertEqual(models[0]["format"], "mlx")
        self.assertTrue(models[0]["vision"])
        self.assertIn("vision_or_multimodal_candidate", models[0]["role_hypotheses"])

    def test_media_models_are_not_classified_as_chat_assistants(self):
        roles = classify_role_hypotheses({"id": "flux-3-image-klein", "architecture": "flux"})
        self.assertEqual(roles, ["media_generation_not_chat"])

    def test_ollama_show_enrichment_records_vision_and_license(self):
        entry = {"id": "inkling-2-mini:latest", "family": "", "role_hypotheses": []}
        enrich_ollama_model(
            entry,
            {
                "capabilities": ["completion", "vision", "tools"],
                "license": "Apache License\nVersion 2.0",
                "details": {"family": "inkling2_loop", "format": "safetensors"},
            },
        )
        self.assertTrue(entry["vision"])
        self.assertEqual(entry["license_name"], "Apache License")
        self.assertIn("vision_or_multimodal_candidate", entry["role_hypotheses"])

    def test_duplicate_runtime_copies_detect_gpt_oss_120b(self):
        report = {
            "runtimes": {
                "lm_studio": {"models": [{"id": "openai/gpt-oss-120b", "size_bytes": 1}]},
                "ollama": {"models": [{"id": "gpt-oss:120b", "size_bytes": 2}]},
            }
        }
        duplicates = find_duplicate_runtime_copies(report)
        self.assertEqual(duplicates[0]["canonical_key"], "gpt-oss-120b")

    def test_registry_candidate_matches_installed_lms_key(self):
        self.assertTrue(
            model_matches_candidate({"id": "google/gemma-4-e4b"}, "gemma4:e4b")
        )
        self.assertTrue(
            model_matches_candidate({"id": "qwen/qwen3.8-27b"}, "qwen3.8:27b")
        )

    def test_missing_role_stays_unapproved(self):
        role = match_role(
            {"id": "R20_reranker", "purpose": "rerank", "candidates": ["bge_reranker"]},
            [{"id": "qwen3:8b", "runtime": "ollama"}],
        )
        self.assertEqual(role["coverage"], "no_installed_candidate")
        self.assertEqual(role["approval"], "not_approved")
        self.assertEqual(role["installed_substitutes"], [])

    def test_shortlist_respects_campaign_caps(self):
        models = [
            {
                "runtime": "ollama",
                "id": f"small-{index}",
                "size_bytes": 2 * 1024**3,
                "role_hypotheses": ["general_assistant_candidate"],
            }
            for index in range(5)
        ]
        shortlist = pick_shortlist(models)
        self.assertLessEqual(len(shortlist["coordinator"]), 2)

    def test_preferred_coordinator_beats_smallest_generic_model(self):
        models = [
            {
                "runtime": "ollama",
                "id": "llama3:latest",
                "size_bytes": 4 * 1024**3,
                "role_hypotheses": ["general_assistant_candidate"],
            },
            {
                "runtime": "ollama",
                "id": "qwen3:8b",
                "size_bytes": 5 * 1024**3,
                "role_hypotheses": ["tool_use_candidate"],
            },
        ]
        shortlist = pick_shortlist(models)
        self.assertEqual(shortlist["coordinator"][0]["id"], "qwen3:8b")

    def test_build_report_never_marks_roles_approved(self):
        inventory = {
            "discovered_at_utc": "2026-12-25T00:00:00+00:00",
            "runtimes": {
                "lm_studio": {"models": []},
                "ollama": {
                    "models": [
                        {
                            "id": "qwen3:8b",
                            "size_bytes": 5_000_000_000,
                            "role_hypotheses": ["general_assistant_candidate"],
                        }
                    ]
                },
            },
        }
        registry = {
            "profiles": [
                {
                    "id": "R03_general_coordinator",
                    "purpose": "dispatch",
                    "candidates": ["qwen3:8b"],
                }
            ]
        }
        report = build_report(inventory, registry)
        self.assertEqual(report["roles"][0]["approval"], "not_approved")
        self.assertFalse(report["download_gate"]["downloads_executed"])


if __name__ == "__main__":
    unittest.main()
