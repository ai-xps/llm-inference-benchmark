# Day 2–4 constellation evidence

**Date:** 25 December 2026  
**Host:** Apple M5 Max, 128 GB unified memory, macOS 27.3  
**Branch:** `research/m5-max-capacity-lab`  
**Status:** Days 2–4 measurable slices executed in one supervised session. No constellation role is approved. The 96-hour soak was not run.

This note records measured local facts. Scenario catalogue scores remain hypotheses. Smoke and token checks are not quality promotions.

## Downloads

The operator instruction on 25 December 2026 approved the missing Day 2 artefacts. Six tags were pulled one at a time. All six succeeded.

| Tag | Installed size | Digest prefix | `/api/show` notes |
| --- | --- | --- | --- |
| `qwen3-embedding:0.6b` | 639 MB | `ac6da0dfba84` | embedding, Q8_0, 595.78M; licence field empty |
| `bge-m3:latest` | 1.2 GB | `790764642607` | embedding, F16, MIT License |
| `granite4:350m` | 708 MB | `5eee845b49c4` | completion/tools, BF16; licence text is Apache 2.0 |
| `granite4:3b` | 2.1 GB | `89962fcc7523` | completion/tools, Q4_K_M, 3.4B; licence text is Apache 2.0 |
| `qllama/bge-reranker-v2-m3:latest` | 635 MB | `06e0e64a6f61` | completion only; community quant; licence field empty |
| `devstral-small-2:latest` | 15 GB | `24277f07f62d` | completion/vision/tools, Q4_K_M, 24.0B; licence field empty |

Free disk after the pulls was 894346653696 bytes. No 120B-class model was loaded. Catalogue pages listed Apache 2.0 for Qwen3-Embedding, Granite 4 and Devstral Small 2, and MIT for BGE-M3. Empty `/api/show` licence fields are recorded as empty.

After the pulls, inventory reported 12 LM Studio records and 17 Ollama records. Duplicate `gpt-oss-120b` and Nomic copies remain. Do not load both copies at once.

## Day 2 screening

Frozen fixtures: `research/day2_frozen_fixtures.yaml`. Protocol: 2 warmups + 10 measured requests. Loopback only. Models unloaded after each candidate.

Attempt 1 used a 128-token output budget. Three candidates returned empty content:

- Ollama `deepseek-r1:14b` analyst
- LM Studio `google/gemma-4-e4b` coordinator
- LM Studio `qwen/qwen3.8-27b` analyst

Those failures are preserved in `day2_specialist_bakeoff_attempt1_max_tokens_128.json`. A labelled retry with a 512-token budget succeeded 10/10 on the same tiny fixtures. DeepSeek still emitted a thinking trace even with `think: false`.

| Role | Candidate | Attempt 1 pass | Retry pass | p50 ms |
| --- | --- | --- | --- | ---: |
| Coordinator | `granite4:350m` | 10/10 | — | 30.9 |
| Coordinator | `qwen3:8b` | 10/10 | — | 117.2 |
| Coordinator | `granite4:3b` | 10/10 | — | 109.4 |
| Coordinator | `google/gemma-4-e4b` | 0/10 empty, finish `length` | 10/10 at 512 tokens | 2303.8 retry |
| Analyst | `qwen3:8b` | 10/10 | — | 570.4 |
| Analyst | `qwen3:32b` | 10/10 | — | 2085.5 |
| Analyst | `deepseek-r1:14b` | 0/10 empty | 10/10 at 512 tokens | 9234.7 retry |
| Analyst | `qwen/qwen3.8-27b` | 0/10 empty, finish `length` | 10/10 at 512 tokens | 7016.2 retry |
| Coding | `qwen/qwen3-coder-next` | 10/10 | — | 231.4 |
| Coding | `devstral-small-2` | 10/10 | — | 513.9 |
| Coding | `qwen2.5-coder:32b` | 10/10 | — | 710.2 |

The fixtures are tiny. A 10/10 token or JSON check is not a role approval.

### Embeddings versus BM25

Two frozen queries. All three embedding models and BM25 hit the labelled document at rank 1. That ceiling means the fixture is too small to rank retrieval quality.

| System | Dimensions | Hit@1 | MRR | Query p50 ms |
| --- | ---: | ---: | ---: | ---: |
| BM25 | — | 2/2 | 1.0 | — |
| `nomic-embed-text:latest` | 768 | 2/2 | 1.0 | 5.6 |
| `qwen3-embedding:0.6b` | 1024 | 2/2 | 1.0 | 5.6 |
| `bge-m3` | 1024 | 2/2 | 1.0 | 7.6 |

### Vision path

The image is a synthetic colour card without rendered invoice text. It tests the VLM request path, not OCR.

Attempt 1 at 128 tokens: `qwen/qwen3-vl-8b` and `qwen/qwen3.8-27b` returned content; `google/gemma-4-e4b` returned empty content. A 512-token retry of Gemma returned 71 characters. No field-level invoice score is claimed.

### Reranker

`qllama/bge-reranker-v2-m3` downloaded, but `/api/embed` returned 501 and `/api/chat` returned 500 (`logits computation` unsupported). R20 stays unapproved.

### 30-run follow-up on screening leaders

These repeats still use the same tiny fixtures. They are operational repeats, not a p95 production claim.

| Role | Model | Measured | Pass | p50 ms | p95 ms |
| --- | --- | ---: | ---: | ---: | ---: |
| Coordinator | `granite4:350m` | 30 | 30 | 29.0 | 33.8 |
| Analyst | `qwen3:32b` | 30 | 30 | 1983.8 | 2050.4 |
| Coding | `qwen/qwen3-coder-next` | 30 | 30 | 220.3 | 225.5 |
| Embedding | `nomic-embed-text:latest` | 30 query repeats | Hit@1 2/2 | 5.5 | — |

## Day 3

Deterministic contract smoke parsed S001–S100, confirmed chains, and kept human gates on S030, S040, S050, S080 and S090. Result: passed. This is not an LLM-quality result.

Thirty synthetic model-backed prompts ran on `qwen3:8b`. 30/30 returned non-empty content. 29/30 passed the frozen token check. S071 asked for `identity`; the model returned a 7-character reply that missed that token. Forecast scores were not promoted.

Five sequential orchestration traces ran with allow-listed tools and human gates. All five completed. No state-changing action ran. Failure-injection cases were handled in the harness. A later concurrency-2 probe on `granite4:350m` returned 2/2 successes in 669.8 ms wall time. That is a bounded fan-out observation, not a multi-agent claim.

## Day 4

Nomic embedding was compared across Ollama `nomic-embed-text:latest` (274 MB, F16) and LM Studio `text-embedding-nomic-embed-text-v1.5` (0.08 GiB). The artefacts are not identical, so the comparison is indicative.

| Runtime | First call ms | Repeat p50 ms | Dimensions |
| --- | ---: | ---: | ---: |
| Ollama | 278.1 | 5.5 | 768 |
| LM Studio | 152.0 | 5.85 | 768 |

Residency policy remains: do not load duplicate Nomic or `gpt-oss-120b` copies in both runtimes. A six-hour soak was not started. 96-hour unattended operation is not claimed.

Cloud prices were taken from the official OpenAI pricing page on 25 December 2026. Example: `gpt-6-luna` Standard short-context $0.10 / $0.50 per 1M input/output tokens. A 2000-in / 128-out example costs $0.000264. Local electricity cost is null because measured kWh and the operator tariff were not supplied. No savings claim is made.

## What this does not claim

- No 24-role approval
- No promotion of the 100 scenario forecast scores
- No multi-agent system
- No production, security, privacy or cost-saving claim
- No six-hour or 96-hour soak
- Historical Apple MLX Qwen3-8B JSONL remains unchanged
- CUDA 30-run, ROCm and vLLM remain incomplete or blocked
