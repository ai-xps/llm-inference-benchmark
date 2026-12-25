# Local Model Runtime Inventory

Discovered: 2026-12-25T21:38:34.789520+00:00

> Read-only inventory. No model was downloaded, loaded, unloaded, or invoked.

## Lm Studio

Status: **api_available**

| Model ID | Type / format | Quantisation | Size (GiB) | State | Role hypotheses |
|---|---|---|---:|---|---|
| nvidia/nemotron-3.5-super-vl | gguf | Q4_K_M | 66.90 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| qwen3.5-122b-a10b | mlx | 4bit | 64.84 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| ltx-2.5 | gguf | Q4_K_M | 12.65 | installed_or_catalogued_locally | media_generation_not_chat |
| nvidia-nemotron-3.5-super-vl-120b-a12b-mlx | mlx | 4bit | 64.66 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| flux-3-image-klein | gguf | Q4_K_M | 3.42 | installed_or_catalogued_locally | media_generation_not_chat |
| kolibri-1-mlx-mixed-4 | mlx | 4bit | 42.18 | installed_or_catalogued_locally | tool_use_candidate |
| openai/gpt-oss-120b | gguf | MXFP4 | 59.03 | installed_or_catalogued_locally | tool_use_candidate |
| qwen/qwen3-coder-next | mlx | 4bit | 41.78 | installed_or_catalogued_locally | software_engineering, tool_use_candidate |
| qwen/qwen3.8-27b | mlx | 4bit | 14.98 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| qwen/qwen3-vl-8b | mlx | 4bit | 5.38 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| google/gemma-4-e4b | mlx | 4bit | 6.39 | installed_or_catalogued_locally | vision_or_multimodal_candidate, tool_use_candidate |
| text-embedding-nomic-embed-text-v1.5 | gguf | Q4_K_M | 0.08 | installed_or_catalogued_locally | retrieval_embeddings |

## Ollama

Status: **api_available**

Version: 0.40.26

| Model ID | Type / format | Quantisation | Size (GiB) | State | Role hypotheses |
|---|---|---|---:|---|---|
| devstral-small-2:latest | gguf | Q4_K_M | 14.14 | installed_on_disk | software_engineering, vision_or_multimodal_candidate, tool_use_candidate |
| qllama/bge-reranker-v2-m3:latest | gguf | Q8_0 | 0.59 | installed_on_disk | retrieval_reranking_candidate |
| granite4:3b | gguf | Q4_K_M | 1.96 | installed_on_disk | tool_use_candidate |
| granite4:350m | gguf | BF16 | 0.66 | installed_on_disk | tool_use_candidate |
| bge-m3:latest | gguf | F16 | 1.08 | installed_on_disk | retrieval_embeddings |
| qwen3-embedding:0.6b | gguf | Q8_0 | 0.60 | installed_on_disk | retrieval_embeddings, tool_use_candidate |
| nomic-embed-text:latest | gguf | F16 | 0.26 | installed_on_disk | retrieval_embeddings |
| inkling-2-mini:latest | safetensors | nvfp4 | 18.80 | installed_on_disk | vision_or_multimodal_candidate, tool_use_candidate |
| llama3:latest | gguf | Q4_0 | 4.34 | installed_on_disk | general_assistant_candidate |
| gpt-oss:20b | gguf | MXFP4 | 12.85 | installed_on_disk | tool_use_candidate |
| deepseek-r1:14b | gguf | Q4_K_M | 8.37 | installed_on_disk | reasoning_candidate, tool_use_candidate |
| phi4:14b | gguf | Q4_K_M | 8.43 | installed_on_disk | general_assistant_candidate |
| gpt-oss:120b | gguf | MXFP4 | 60.88 | installed_on_disk | tool_use_candidate |
| gemma3:4b | gguf | Q4_K_M | 3.11 | installed_on_disk | vision_or_multimodal_candidate |
| qwen2.5-coder:32b | gguf | Q4_K_M | 18.49 | installed_on_disk | software_engineering, tool_use_candidate |
| qwen3:32b | gguf | Q4_K_M | 18.81 | installed_on_disk | tool_use_candidate |
| qwen3:8b | gguf | Q4_K_M | 4.87 | installed_on_disk | tool_use_candidate |

## Duplicate runtime copies

These artefacts appear in more than one local runtime. Do not load both copies at once.

| Canonical key | Copies |
|---|---|
| gpt-oss-120b | lm_studio:openai/gpt-oss-120b, ollama:gpt-oss:120b |
| nomic-embed-text | lm_studio:text-embedding-nomic-embed-text-v1.5, ollama:nomic-embed-text:latest |

## Interpretation

Role hypotheses are name/metadata heuristics only. Promote a model to an approved role only after checking its exact model card, licence, modality, runtime, prompt format, memory profile, tool behaviour and task evaluation.
