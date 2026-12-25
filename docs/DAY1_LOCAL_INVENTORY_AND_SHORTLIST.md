# Day 1 local inventory and shortlist

**Date:** 25 December 2026  
**Host:** Apple M5 Max, 128 GB unified memory, macOS 27.3  
**Branch:** `research/m5-max-capacity-lab`  
**Status:** Day 1 inventory, shortlist, and small-model compatibility smoke executed. No role is approved. No model was downloaded.

This note records measured local facts. Public catalogue listings remain separate from installed inventory. Scenario scores in the 100-scenario matrix remain hypotheses.

## Host baseline

| Item | Observed value |
| --- | --- |
| Chip / model | Apple M5 Max / Mac17,6 |
| Unified memory | 137438953472 bytes (128 GiB) |
| Power | AC Power; battery charging |
| Thermal | No thermal or performance warning recorded |
| Free disk | 852 GiB available on `/System/Volumes/Data` |
| Python | 3.12.13 in the project uv environment |
| MLX / MLX-LM | 0.33.0 / 0.32.2 |
| LM Studio API | `http://127.0.0.1:1234`, native `/api/v1/models` |
| Ollama | server 0.40.26; CLI warning that client is 0.40.19 |
| Loaded models at inventory | none in LM Studio or Ollama |

Memory available during the later smoke was about 70 GiB. That is an observation, not a capacity claim.

## Inventory result

Read-only discovery wrote:

- `artifacts/local-model-inventory/day-1/local_model_inventory.json`
- `artifacts/local-model-inventory/day-1/local_model_inventory.md`

| Runtime | Installed records | Loaded at inventory |
| --- | ---: | ---: |
| LM Studio | 12 | 0 |
| Ollama | 11 | 0 |

LM Studio disk use reported by the local models directory is about 384 GiB. Ollama models occupy about 159 GiB. These are storage figures, not runtime memory.

### Duplicate runtime copies

Do not load both copies at once:

- `openai/gpt-oss-120b` in LM Studio and `gpt-oss:120b` in Ollama
- Nomic embed in LM Studio and `nomic-embed-text:latest` in Ollama

### Non-chat artefacts

`flux-3-image-klein` and `ltx-2.5` are installed in LM Studio. They are recorded as media-generation models, not chat assistants.

## Campaign shortlist

The shortlist prefers already installed models and stays inside the Day 1 caps. Every entry is `installed_untested` until a later bake-off.

| Bucket | Installed candidates |
| --- | --- |
| Coordinator | Ollama `qwen3:8b`; LM Studio `google/gemma-4-e4b` |
| Analyst | LM Studio `qwen/qwen3.8-27b`; Ollama `qwen3:32b`; Ollama `deepseek-r1:14b` |
| Coder | LM Studio `qwen/qwen3-coder-next`; Ollama `qwen2.5-coder:32b` |
| Vision | LM Studio `google/gemma-4-e4b`; `qwen/qwen3-vl-8b`; `qwen/qwen3.8-27b` |
| Embedding | Ollama `nomic-embed-text:latest`; LM Studio Nomic embed |

R20 reranker has no installed candidate. A chat or embedding model is not treated as a reranker.

R18/R19 currently have Nomic substitutes only. The registry still prefers Qwen3-Embedding or BGE-M3 after a download approval.

## Small-model compatibility smoke

Synthetic prompt only. This is load-and-reply evidence, not a quality score.

| Runtime | Model | Result | Notes |
| --- | --- | --- | --- |
| Ollama | `nomic-embed-text:latest` | succeeded | 768-dimensional embedding |
| Ollama | `gemma3:4b` | succeeded | returned the smoke token |
| Ollama | `qwen3:8b` | succeeded | thinking disabled; returned the smoke token |
| LM Studio | `google/gemma-4-e4b` | succeeded on retry | first attempt used `max_tokens=16`; reasoning consumed the budget and content was empty |

The first LM Studio attempt is preserved in `day1_small_model_smoke_attempt1_max_tokens_16.json`. After the retry, both runtimes reported no loaded models.

LM Studio `lms load --estimate-only google/gemma-4-e4b` reported 8.95 GiB estimated GPU/total memory with LOW confidence. That estimate is not a measured residency figure.

## Download gate

Day 1 executed no download. A later 25 December 2026 operator instruction approved the missing artefacts. Day 2–4 evidence is in [DAY2_DAY4_CONSTELLATION_EVIDENCE.md](DAY2_DAY4_CONSTELLATION_EVIDENCE.md). The original Day 1 gate listed:

1. `qwen3-embedding:0.6b`
2. `bge-m3`
3. `granite4:3b`

Do not download the public catalogue. Do not load 120B-class models until a dedicated memory preflight.

## What this does not claim

- No 24-role approval
- No 100-scenario quality result
- No orchestration or multi-agent execution
- No cost saving
- No Day 2 specialist bake-off
- Historical Apple MLX Qwen3-8B JSONL remains unchanged
