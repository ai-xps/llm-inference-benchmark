import unittest

from scripts.discover_local_model_runtimes import (
    classify_role_hypotheses,
    parse_lmstudio_models,
    parse_ollama_running,
    parse_ollama_tags,
)


class RuntimeInventoryTests(unittest.TestCase):
    def test_ollama_tags_preserve_identity_digest_and_size(self):
        payload = {
            "models": [{
                "name": "qwen3-embedding:0.6b",
                "size": 639000000,
                "digest": "abc123",
                "details": {
                    "format": "gguf",
                    "family": "qwen3",
                    "parameter_size": "0.6B",
                    "quantization_level": "Q4_0",
                },
            }]
        }
        models = parse_ollama_tags(payload)
        self.assertEqual(len(models), 1)
        self.assertEqual(models[0]["digest"], "abc123")
        self.assertEqual(models[0]["size_bytes"], 639000000)
        self.assertIn("retrieval_embeddings", models[0]["role_hypotheses"])

    def test_ollama_running_models_are_marked_loaded(self):
        models = parse_ollama_running({"models": [{"name": "gemma4:12b", "size": 1}]})
        self.assertEqual(models[0]["loaded_state"], "loaded_in_memory")

    def test_lm_studio_v1_model_shape(self):
        payload = {
            "models": [{
                "key": "publisher/model",
                "display_name": "Model",
                "type": "llm",
                "publisher": "publisher",
                "architecture": "qwen",
                "quantization": {"name": "Q4_K_M", "bits_per_weight": 4.5},
                "size_bytes": 1234,
                "params_string": "8B",
                "loaded_instances": [],
            }]
        }
        models = parse_lmstudio_models(payload, "native_v1")
        self.assertEqual(models[0]["id"], "publisher/model")
        self.assertEqual(models[0]["quantization"], "Q4_K_M")
        self.assertEqual(models[0]["size_bytes"], 1234)
        self.assertIsNone(models[0]["format"])

    def test_role_hypotheses_are_not_empty_for_coder(self):
        roles = classify_role_hypotheses({"id": "devstral-small-2:24b"})
        self.assertIn("software_engineering", roles)


if __name__ == "__main__":
    unittest.main()
