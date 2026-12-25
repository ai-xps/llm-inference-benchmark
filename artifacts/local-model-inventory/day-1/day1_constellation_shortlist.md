# Day 1 constellation shortlist

Generated: 2026-12-25T21:11:32.724121+00:00

Installed models are candidates only. No role is approved.

Installed model records: 23
Roles with no installed candidate: R20_reranker

## Campaign shortlist

### coordinator

| Runtime | Model | Size (GiB) | Format | Status |
|---|---|---:|---|---|
| ollama | qwen3:8b | 4.87 | gguf | installed_untested |
| lm_studio | google/gemma-4-e4b | 6.39 | mlx | installed_untested |

### analyst

| Runtime | Model | Size (GiB) | Format | Status |
|---|---|---:|---|---|
| lm_studio | qwen/qwen3.8-27b | 14.98 | mlx | installed_untested |
| ollama | qwen3:32b | 18.81 | gguf | installed_untested |
| ollama | deepseek-r1:14b | 8.37 | gguf | installed_untested |

### coder

| Runtime | Model | Size (GiB) | Format | Status |
|---|---|---:|---|---|
| lm_studio | qwen/qwen3-coder-next | 41.78 | mlx | installed_untested |
| ollama | qwen2.5-coder:32b | 18.49 | gguf | installed_untested |

### vision

| Runtime | Model | Size (GiB) | Format | Status |
|---|---|---:|---|---|
| lm_studio | google/gemma-4-e4b | 6.39 | mlx | installed_untested |
| lm_studio | qwen/qwen3-vl-8b | 5.38 | mlx | installed_untested |
| lm_studio | qwen/qwen3.8-27b | 14.98 | mlx | installed_untested |

### embedding

| Runtime | Model | Size (GiB) | Format | Status |
|---|---|---:|---|---|
| ollama | nomic-embed-text:latest | 0.26 | gguf | installed_untested |
| lm_studio | text-embedding-nomic-embed-text-v1.5 | 0.08 | gguf | installed_untested |

## Role coverage

| Role | Coverage | Installed matches |
|---|---|---|
| R01_fast_intent_classifier | installed_substitute_untested | substitute: ollama:qwen3:8b, lm_studio:google/gemma-4-e4b, ollama:gemma3:4b |
| R02_sensitivity_triage | installed_untested | lm_studio:google/gemma-4-e4b, ollama:qwen3:8b |
| R03_general_coordinator | installed_untested | ollama:qwen3:8b, lm_studio:qwen/qwen3.8-27b |
| R04_structured_extractor | installed_untested | ollama:qwen3:8b, lm_studio:google/gemma-4-e4b |
| R05_general_assistant | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R06_deep_analyst | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R07_independent_critic | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R08_long_context_analyst | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R09_coding_specialist | installed_untested | lm_studio:qwen/qwen3-coder-next |
| R10_senior_coding_specialist | installed_untested | lm_studio:qwen/qwen3-coder-next |
| R11_code_security_reviewer | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R12_sql_data_analyst | installed_substitute_untested | substitute: lm_studio:qwen/qwen3-coder-next, ollama:qwen2.5-coder:32b |
| R13_numeric_reasoning | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R14_visual_document_analyst | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R15_lightweight_vision_triage | installed_untested | lm_studio:google/gemma-4-e4b |
| R16_large_multimodal_analyst | installed_untested | lm_studio:nvidia/nemotron-3.5-super-vl, lm_studio:nvidia-nemotron-3.5-super-vl-120b-a12b-mlx |
| R17_video_summariser | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R18_embedding_specialist | installed_substitute_untested | substitute: ollama:nomic-embed-text:latest, lm_studio:text-embedding-nomic-embed-text-v1.5 |
| R19_code_document_retrieval | installed_substitute_untested | substitute: ollama:nomic-embed-text:latest, lm_studio:text-embedding-nomic-embed-text-v1.5 |
| R20_reranker | no_installed_candidate | — |
| R21_multilingual_translator | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R22_knowledge_graph_extractor | installed_untested | ollama:qwen3:8b, lm_studio:qwen/qwen3.8-27b |
| R23_workflow_planner | installed_untested | lm_studio:qwen/qwen3.8-27b |
| R24_tool_call_specialist | installed_untested | lm_studio:qwen/qwen3.8-27b |

## Download gate

No download was executed. Priority candidates if later approved: qwen3-embedding:0.6b, bge-m3, granite4:3b
