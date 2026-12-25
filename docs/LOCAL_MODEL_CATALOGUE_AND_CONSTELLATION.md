# Local Model Catalogue and Constellation — LM Studio + Ollama

**Snapshot date:** 25 December 2026  
**Target host:** Apple M5 Max, 128 GB unified memory  
**Purpose:** identify candidate models and runtimes for a role-based local AI system. This is a public-catalogue review, not an inventory of models already installed on the user's Mac.

## 1. Executive interpretation

The five initial profiles should become a **model constellation**: multiple interchangeable specialists organised by task, context, modality, cost, safety and measured fit. The goal is not to use every model. The goal is to discover which model is the best available local component for each task and how several components produce a more useful result together.

Two catalogues matter:

- **LM Studio Model Catalog:** the current public catalogue page reports 63 entries: 53 listed as Local and 10 as Cloud. Its model search supports filtering by tool use, reasoning, vision and format. On Apple Silicon, LM Studio documents GGUF through llama.cpp and MLX model support; `lms get` can filter for `--mlx` or `--gguf`. The catalogue is a curated front door, not the entire Hugging Face universe. A model's presence in this catalogue does not mean it is installed, loaded, tested, or suitable for this Mac.
- **Ollama Library:** a broad, searchable model library, with local and cloud availability and capability filters for tools, thinking, vision, embeddings and decision models. Model families can have many tags with different parameter counts, quantisations, contexts and formats. The exact local inventory must be read from the running local Ollama server rather than inferred from the public library.

Official entry points:
- [LM Studio model catalogue](https://lmstudio.ai/models)
- [LM Studio local-only catalogue](https://lmstudio.ai/models?channel=local)
- [LM Studio model downloads](https://lmstudio.ai/docs/app/basics/download-model)
- [LM Studio CLI](https://lmstudio.ai/docs/cli)
- [LM Studio native API — list models](https://lmstudio.ai/docs/developer/rest/list)
- [Ollama model library](https://ollama.com/search)
- [Ollama model API — local inventory](https://docs.ollama.com/api/tags)
- [Ollama model API — models currently in memory](https://docs.ollama.com/api/ps)

## 2. LM Studio catalogue — notable local candidates

The following are representative candidates visible in the current local catalogue. Parameter counts, model formats, quantisation choices, minimum memory and context support vary by specific downloadable artefact. Validate the actual selected model card and file before use.

| Model family / card | Catalogue-reported profile | Candidate roles | M5 Max interpretation |
|---|---|---|---|
| Qwen4 35B A3B | Hybrid MoE, 35B family, about 3B active; local GGUF and MLX options; catalogue page shows a 21.5 GB smallest listed file and a 22 GB RAM minimum | General reasoning, coding, tool use, vision, long-document synthesis | High-priority candidate. Start with the exact 4-bit/MLX or GGUF artefact and a conservative context. Its 1M advertised context is not a promise of 1M usable tokens on this host. |
| Qwen3.8 27B | Dense 27B vision-language family, reasoning and tool use, 262K context advertised | Professional assistant, research, coding, visual analysis | Strong broad specialist candidate. Ollama has an MLX tag; test the actual runtime/format, not just the family name. |
| Gemma 4 | 5.1B/7.9B/12B/26B/31B variants, tool use, reasoning and vision | Small coordinator, multimodal assistant, document extraction, generalist and analyst | Particularly useful size ladder. Small edge variants and 12B are early choices; 26B/31B are deeper candidates. |
| Mistral 5 Nano | 95.2B MoE, 6.7B active, vision/tool/reasoning in catalogue | Complex coding, agentic planning, multimodal analysis | Stretch candidate. Active parameters are not total weights; verify quantised artifact size, memory pressure and context. |
| Muse Glimmer 1.5 30B | Dense vision-language model, tool use and reasoning, 1M context advertised | Local coding agent, visual analysis, long multi-step work | Compare against Qwen4 and Gemma 4 as an independent model family. |
| Inkling 2 Mini 26.4B | Compact multimodal / reasoning entry with tool use | Visual reasoning, document workflows, planning | Candidate for an alternative-family comparison; verify model/runtime support. |
| LFM3-VL-2B | About 1.92B, vision and video, tool/reasoning markers, 128K context advertised | Fast visual triage, image/video classification, page screening | Excellent low-memory candidate if the actual task quality is sufficient; do not assume it replaces OCR or deterministic extraction. |
| Flint 40B | MoE, about 2.5B active, reasoning and multi-turn tool use | Coding agents, sequential tool workflows | Specialist comparison candidate; confirm quantisation and MLX/llama.cpp compatibility. |
| NVIDIA Nemotron 3.5 Super VL 120B | 120B vision-language MoE, about 12B active, 1M context advertised | Large multimodal reasoning, visual enterprise workflows | Large-model stretch tier. Weight residency, KV cache and other model residency must be measured before any download. |
| Nemotron 3 Omni 30B | Multimodal language/vision/audio family, tool use and reasoning | Cross-modal sub-agent, audio/visual content processing | Evaluate only if the runtime implements the exact modalities needed. |
| Nemotron 3 Super 120B | 120B hybrid MoE, 12B active, long context advertised | Large analyst, multi-step tool work | Alternative to Mistral 5 Nano / Qwen4 at the high-memory end. |
| DeepSeek V4 Flash 284B | Large MoE, about 13B active, reasoning/coding/tool-use, long context advertised | Long-horizon coding and analysis | Not a first-pass local model. Total expert weights dominate storage; an active-parameter count is not a memory estimate. |
| Laguna S 2.1 118B | MoE, about 8B active, tool/reasoning and long context | Large coding specialist | Stretch option after smaller coding models fail task gates. |
| Bonsai 27B | 1-bit/ternary Qwen-derived variants, vision/reasoning/tool use | Low-bit local reasoning and multimodal workloads | Research candidate; verify model lineage, license, quantisation and quality, especially for critical tasks. |
| Granite 4.1 | 3B, 8B, 30B family with stronger tool use/instruction following | Extraction, classification, enterprise assistant, tool-oriented work | Strong candidate for schema-first business workflows and a different-family verifier. |
| Qwen3.5 | 2B/4B/9B/27B/35B family; tool/reasoning/vision in catalogue | Broad generalist, multimodal tasks, size-graded routing | Use as a family to benchmark across budget tiers; choose per artefact rather than treating family performance as uniform. |
| LFM2-24B-A2B | 24B hybrid model family, 2B active, local-first positioning | Lightweight-on-compute generalist, routing and assistant tasks | Candidate for comparing active-compute efficiency against total memory footprint. |
| Qwen3-Coder-Next | 80B MoE / 3B active, coding-agent focus, long-horizon workflows | Repository reasoning, editing, test-writing and repair | Strong portfolio candidate. The prior MLX conversion candidate is about 44.8 GB. Full weights still matter; test 8K/16K/32K first. |
| GLM-4.7 30B | Coding/tool-calling focused local model | Code review, structured coding tasks | Useful independent coder comparison if the selected artefact is supported. |
| FunctionGemma 270M | Small tool/function-calling specialist | Narrow intent-to-tool routing and argument proposal | Not a general-purpose assistant. Treat as a specialised tool-call proposal model with strict schema validation. |
| GLM-4.6V-Flash 9B | Compact vision-language model | Image/document triage and extraction | Candidate for low-latency VLM comparison. |
| Devstral 2 / Devstral Small 2 | 24B and 123B coding-agent variants, tool use; newer Small 2 card reports image input | Codebase exploration, multi-file edits, engineering agents | Devstral Small 2 is the realistic first comparison; Devstral 2 123B is a large-memory stretch. |

### Cloud-only entries are not local models

LM Studio's public catalogue also lists cloud-accessible very large models, including current DeepSeek V4.1 Flash, GLM 5.4, Kimi K3.1 Pro and other frontier-scale entries. They can be considered as optional escalation routes only when the task's sensitivity policy permits external processing and usage is approved. They are not local/offline M5 Max capabilities. "Available in LM Studio" must therefore be recorded with a channel field: `local-download`, `local-installed`, `local-loaded`, or `cloud-remote`.

## 3. Ollama Library — model families and specific variants

Ollama's library is tag-oriented. A family name is not a sufficient model identity: the exact tag determines the variant, size, context, modality and often the quantisation/runtime artefact. The public library and cloud model channel must be distinguished from the locally installed store.

| Family / tag examples | Official library evidence | Constellation role | M5 Max deployment view |
|---|---|---|---|
| `gemma4:e2b`, `gemma4:e4b` | 4.6–9.5 GB ranges; 128K family context; text/image; MLX tags also listed | Fast multimodal edge specialist | Early local candidates. Compare with a small text-only coordinator. |
| `gemma4:12b` | About 7.7–8.0 GB; 256K context shown | General reasoning and visual assistant | Practical middle tier; measure context/cache growth. |
| `gemma4:26b` | About 16–19 GB; 256K; MoE 26B with about 3.8B active in card | Strong generalist and deep analyst | Strong candidate for persistent analyst use if measured memory budget allows. |
| `gemma4:31b` | About 19–20 GB; 256K; dense | Higher-quality generalist / second reviewer | Compare against Qwen4 35B A3B and Qwen3.8. |
| `qwen3.8:27b` | About 18–19 GB; 256K; text and image; MLX tag listed | Coding, professional work, research, long-horizon tasks, vision | Very high-priority generalist candidate. Confirm the chosen MLX/GGUF runtime. |
| `qwen3-coder-next` | Coding-agent model focused on local development/tool workflows | Coding specialist | Compare against Devstral Small 2 and Qwen3-Coder 30B. |
| `qwen3-coder:30b` | About 19 GB; 256K; about 3.3B active | Repository-scale coding | Strong candidate; use the 30B tag, not the 480B tag. |
| `qwen3-coder:480b` | About 290 GB; requires at least 250 GB memory in library guidance | Cloud or multi-GPU research | Not suitable for this 128 GB Mac as a normal local run. |
| `devstral` / `devstral:24b` | About 14 GB; 128K context; text and tool calling | Code exploration and edit agent | Viable coding baseline; legacy text-only vision encoder removed. |
| `devstral-small-2:24b` | About 15 GB; 384K context; text/image | Code agent with visual input | High-priority comparison for repository tasks plus screenshots/diagrams. |
| `devstral-2:123b` | About 75 GB; 256K context | High-end coding specialist | Plausible stretch on a 128 GB machine, but context KV, runtime overhead and other models require careful capacity tests. |
| `granite4:350m`, `:1b`, `:3b` | 708 MB / 3.3 GB / 2.1 GB examples, long context variants and tool calling | Small classifier, extraction, RAG, tool-calling assistant | Excellent low-cost comparison; choose exact tag by quality/speed. |
| `granite4:32b-a9b-h` / `small-h` | Model family includes 32B-A9B hybrid option | Higher-capability structured enterprise assistant | Candidate after 3B/8B baseline; full storage requirements still matter. |
| `qwen3-embedding:0.6b` | 639 MB; 32K context | Low-cost embedding | First retrieval baseline. |
| `qwen3-embedding:4b` | About 2.5 GB; 40K context | Higher-quality semantic retrieval | Compare if the 0.6B model misses recall/quality requirements. |
| `qwen3-embedding:8b` | About 4.7 GB; 40K context | Strong multilingual/code retrieval | Higher-cost local embedding option; test query quality and throughput. |
| `bge-m3` | 567M embedding family; multilingual and multi-functionality | Multilingual retrieval and lexical/vector hybrid support | Strong independent embedding baseline. |
| `embeddinggemma` | Official embedding use, local embedding endpoint example | Compact retrieval and semantic indexing | Candidate for a light retrieval index; benchmark against Qwen3-Embedding and BGE-M3. |
| `qwen3.8` | Tool use, thinking, vision; local text/image tags and 256K family context | General agent/research/visual work | Strong all-rounder candidate, but should not become the default for every task. |
| `glm-5.3:cloud` | 753B cloud model, tools/thinking, 1M context | Remote high-end coding/reasoning escalation | Cloud-only path; network, retention, privacy and price policy required. |
| `deepseek-v4.1-flash:cloud` | 763B cloud model, vision/tools/thinking, 1M context | Remote frontier escalation and parallel tool calling | Not local/offline. Include only in an approved external fallback comparison. |

The Ollama model cards provide exact pull/run commands and model-tag metadata. Useful examples:
- [Gemma 4](https://ollama.com/library/gemma4)
- [Qwen3.8](https://ollama.com/library/qwen3.8)
- [Qwen3-Coder](https://ollama.com/library/qwen3-coder)
- [Qwen3-Coder-Next](https://ollama.com/library/qwen3-coder-next)
- [Devstral Small 2](https://ollama.com/library/devstral-small-2)
- [Devstral 2](https://ollama.com/library/devstral-2)
- [Granite 4](https://ollama.com/library/granite4)
- [Qwen3-Embedding](https://ollama.com/library/qwen3-embedding)
- [BGE-M3](https://ollama.com/library/bge-m3)

## 4. Runtime support and orchestration implications

### LM Studio

LM Studio is not just a GUI model catalogue. Its current developer surface provides:
- `lms ls`: local disk inventory; `lms ps`: loaded model inventory.
- `lms get`: search and download, with explicit `--mlx` and `--gguf` filters.
- `lms load`: context length, GPU offload, TTL and estimate-only memory checks; `lms unload` handles model release.
- Native REST `GET /api/v1/models`: lists installed models, types (LLM, embedding, decision), publishers, keys, architecture, quantisation, file size, parameter string and loaded instances.
- OpenAI-compatible endpoints for chat, models, embeddings, structured output and tool use; Anthropic-compatible endpoints; native REST and stateful chat/MCP surfaces.
- llmster headless service and the desktop service mode.
- Just-in-time model loading and idle auto-unload.

Recommended orchestration use:
1. Query `/api/v1/models` at start-up; do not hard-code model IDs.
2. Resolve a semantic profile to an exact local `key` and record quantisation, size and type.
3. Estimate memory before loading; choose a conservative context length.
4. Load with TTL; call the selected endpoint; record request and response telemetry; unload or let TTL evict according to the measured residency policy.
5. Test tool calling and structured outputs against the exact model/runtime combination; API compatibility does not prove that every model has reliable tool-use formatting.

### Ollama

Ollama provides:
- `GET /api/tags`: locally installed models, sizes, digests, formats, family metadata, quantisation, and modified date.
- `GET /api/ps`: models currently loaded in memory and their runtime metadata.
- `POST /api/show`: model details and capabilities.
- `POST /api/chat`: messages, tool definitions and tool-call round trips.
- `POST /api/embed`: single and batched embeddings.
- Vision-capable chat requests with image inputs.
- OpenAI-compatible chat/responses/models/embeddings, and audio endpoints where supported by the selected model/runtime.
- Model tags with context, format and quantisation variations; a cloud namespace that is distinct from locally pulled weights.

Recommended orchestration use:
1. Query `/api/tags` and `/api/ps`; compare the model digest, size and tag against the registry.
2. Use `/api/show` to verify details and capabilities for the exact installed model.
3. Call the native `/api/chat` for supported tools, `/api/embed` for retrieval, and vision input only for a model that documents it.
4. Set `keep_alive`, context and concurrency deliberately; observe loaded model footprint and swap churn.
5. Treat names ending `:cloud` or remote cloud API hosts as external processing, not local inference.

### Coexistence policy

Do not run LM Studio and Ollama copies of the same 30B/70B model at the same time by default. They share Apple unified memory. The deployment controller should select a serving owner for each model artefact and avoid duplicate weight/KV allocation. Keep one runtime as the primary route for each artefact; compare runtimes in controlled A/B experiments.

A reasonable initial arrangement is:
- **MLX-LM** for already measured Apple MLX baseline and the pinned Qwen3-32B research configs.
- **LM Studio** for model discovery, local inventory, convenient API serving and MLX/GGUF comparisons.
- **Ollama** for local model library breadth, tool/vision/embedding APIs and model tags/management.
- **A single selected serving plane** for each production-style demonstration, chosen from benchmark evidence. The existence of several runtimes does not justify multiple simultaneously running daemons or duplicate model copies.
- **Direct Python / deterministic service components** for retrieval, SQL/Python calculations, validation and safety checks.

## 5. Candidate model roles — an extensible registry

A model entry may fill one or several roles, but role assignment is earned by task-specific evaluation. This catalogue should be implemented as a registry with:
- stable internal profile ID;
- source/provider and catalogue URL;
- exact model family and model tag/key;
- source and conversion revisions;
- licence and attribution;
- model type and modality;
- parameter count, active parameter count (both if MoE), downloaded size and quantisation;
- advertised native context and tested usable context;
- runtime and runtime version;
- tool/structured-output/vision/audio/embedding support proven for the exact artifact;
- memory envelope by context and concurrency;
- quality, reliability and safety scores with raw evidence links;
- approved domains, excluded domains and human-review requirements;
- status: discovered, candidate, downloaded, loaded, smoke-tested, benchmarked, approved, blocked, retired.

### 24 roles to test

| Role ID | Role | Candidate model families | How it contributes | Required evidence |
|---|---|---|---|---|
| R01 | Fast intent classifier | Granite 4 350M/1B/3B, FunctionGemma 270M, Gemma4 E2B | Classifies task, output contract and route | Confusion matrix, calibration, abstention and latency |
| R02 | Request/sensitivity triage | Deterministic policy + small Granite/Gemma | Suggests sensitivity class; deterministic rules remain authoritative | False-negative privacy test, policy consistency |
| R03 | General coordinator | Qwen3-8B, Qwen3.8 27B, Gemma4 E4B/12B | Decomposes work, dispatches specialist calls | Plan validity, dispatch accuracy, token cost |
| R04 | Routine structured extractor | Granite4 3B/8B, Gemma4 E4B, Qwen3-8B | Produces typed JSON from forms/text | Exact schema validity, field F1, quote integrity |
| R05 | General knowledge assistant | Gemma4 12B/26B, Qwen3.8 27B, Qwen4 35B | Answers general business and research questions | Task correctness, groundedness, latency |
| R06 | Deep analyst/reasoner | Qwen4 35B A3B, Gemma4 26B/31B, Qwen3.8 27B | Complex synthesis, multi-step reasoning | Frozen expert-labelled task score, tokens and retries |
| R07 | Independent critic/verifier | Different family from generator, e.g. Granite4 8B or Gemma4 12B/26B | Challenges unsupported claims and catches omissions | False accept/false reject, disagreement and human adjudication |
| R08 | Long-context analyst | Qwen3.8 27B, Qwen4 35B, Gemma4 26B/31B | Long document analysis with retrieval fallback | Quality vs context length, KV memory, truncation |
| R09 | Coding specialist | Qwen3-Coder 30B, Qwen3-Coder-Next, Devstral Small 2 | Codebase exploration, patch proposals and tests | Test pass rate, accepted patch rate, defect/vulnerability rate |
| R10 | Senior coding specialist | Coder-Next, Devstral 2 123B, Mistral 5 Nano | Harder repository tasks and review | Same fixed SWE suite, completion time, memory fit |
| R11 | Code reviewer/security explainer | Granite4, Qwen3.8, separate coder-family reviewer | Reviews diffs, explains scanner findings | Precision/recall against labelled defects, false reassurance |
| R12 | SQL/data analyst | Qwen coder family, Granite4, Qwen4 | Converts intent into candidate SQL and explains output | Query execution correctness, read-only enforcement, row-level ACL |
| R13 | Math/numeric explainer | Qwen4/Gemma4 with Python/SQL tool | Explains deterministic results | Exact numeric result must come from code; explanation fidelity |
| R14 | Visual document analyst | Gemma4, Qwen3.8, Qwen4, Devstral Small 2 | Reads screenshots, diagrams, scans and visual pages | Field F1, region grounding, page provenance |
| R15 | Lightweight vision triage | LFM3-VL-2B, Gemma4 E2B/E4B | Classifies page/image type and routes harder visual work | Recall on rare classes, speed and memory |
| R16 | Large multimodal analyst | Mistral 5 Nano, Nemotron 3.5 Super VL, Muse Glimmer | Rich vision/multimodal reasoning | Task-specific quality, memory and unsupported-modality tests |
| R17 | Video summariser | Qwen3.8 / suitable Gemma/LFM vision models where runtime supports video | Samples and summarises clips with timestamps | Event recall, timestamp fidelity, frame budget |
| R18 | Embedding specialist | Qwen3-Embedding 0.6B/4B/8B, BGE-M3, EmbeddingGemma | Local semantic and multilingual embeddings | Recall@k, nDCG, latency, index size |
| R19 | Code/document retrieval | Qwen3 embedding and BGE-M3; lexical BM25 | Retrieves code, symbols, documents and snippets | MRR, Recall@k, ACL correctness, source freshness |
| R20 | Reranker (separate model family) | Evaluate compatible cross-encoder/reranker artifacts outside assumed chat model catalogue | Reorders retrieved candidates | nDCG/Recall delta vs latency and CPU/GPU cost |
| R21 | Multilingual translator | Qwen3.8, Gemma4, appropriate multilingual model | Translate and normalise cross-language content | Human translation score, named entity preservation |
| R22 | Knowledge graph extraction | Qwen3-8B/Gemma4 + strict graph schema | Suggests entities/relations for validation | Precision/recall, provenance, schema validity |
| R23 | Workflow planner | Qwen4/Gemma4/Qwen3.8 | Plans bounded actions and dependencies | Plan executability, scope adherence, step count |
| R24 | Tool-call specialist | FunctionGemma, Granite4, Qwen3.8 | Proposes typed function calls | Schema validity, correct tool selection, zero unauthorised calls |

Audio transcription and speech generation should be separate modality services (for example Whisper-family ASR or a compatible TTS runtime), not assumed to be ordinary chat-model capabilities. Register them in the same model inventory, but do not call them supported until the exact runtime/model/API is verified. Similarly, reranking often needs a dedicated cross-encoder rather than a chat model pretending to be a ranker.

## 6. Selection and routing policy

Model choice is a constrained optimisation problem, not a name-based leaderboard:

`utility = quality_gate × policy_gate × reliability_gate × latency_fit × memory_fit × cost_fit`

A hard failure in privacy, permissions, tool safety or task quality cannot be compensated for by speed or low cost.

1. Enforce data access and task policy first.
2. Determine modality and output contract.
3. Estimate prompt/context length and expected output.
4. Identify installed, compatible model candidates from LM Studio/Ollama local inventory.
5. Eliminate candidates that fail licence, modality, context, memory or quality constraints.
6. Prefer smallest model proven above the quality threshold.
7. Use a different-family verifier for high-impact claims where justified.
8. Use tools for arithmetic, SQL execution, tests, policy checks, code scanning and source lookup.
9. Abstain or escalate when no available profile meets the gate.
10. Log exact runtime, model tag/key, model digest, quantisation, context, concurrency, policy route and reason.

Routing should support:
- fast path: one small model, no tool fan-out;
- retrieve-then-answer: embedding + lexical search + analyst;
- specialist chain: coordinator → specialist → critic;
- fan-out/fan-in: bounded independent specialists for genuinely parallel subproblems;
- deterministic workflow: model interprets, tools execute, human approves;
- multimodal workflow: visual/audio model → text/structured record → verifier;
- escalation workflow: small model fails quality/uncertainty gate → deeper local model → optional approved cloud or human escalation.

## 7. Model/runtime discovery — never assume the user's inventory

The Mac's actual installed models were unknown until the local discovery script ran on 25 December 2026. The Day 1 snapshot is recorded in [DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md](DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md). Public catalogue listings remain distinct from that installed inventory. The script introduced in this repository is read-only: it checks loopback-only LM Studio/Ollama APIs and CLI inventory, records model metadata/digests/quantisation/size/context/loaded state, and creates a registry snapshot. It does not download, load, unload, invoke inference, or transmit model data.

Run:

```bash
python scripts/discover_local_model_runtimes.py --output-dir artifacts/local-model-inventory
```

Expected sources:
- LM Studio `GET /api/v1/models` (fallback: `/api/v0/models`, then `/v1/models`).
- Ollama `GET /api/tags` and `GET /api/ps`.
- `lms ls`, `lms ps`, `ollama list`, `ollama --version` as available read-only fallbacks.

The report must distinguish:
- public catalogue candidate;
- present on local disk;
- loaded into memory now;
- actual runtime/format;
- verified capability by smoke test;
- approved role after evaluation.

It must not capture prompts, conversations, model outputs, API keys, private repository content or other sensitive data.

## 8. Practical memory and residency rules for the M5 Max

- Treat 128 GB as a shared unified-memory pool, not 128 GB of free model RAM. Keep 15–20 GiB of practical headroom as the default safety reserve.
- Estimate weight file size, loading overhead, context-dependent KV cache, image/video/audio encoders, batch/concurrency buffers and macOS before loading.
- For quantised weights, use actual model file size and runtime telemetry; a rough parameter × bits estimate is only a lower-bound sanity check.
- MoE active parameters predict compute per token; they do not describe the memory required to hold all experts. For example Qwen3-Coder-Next is 80B total/3B active, not a 3B-weight model.
- Advertised maximum context is a model/runtime feature, not a tested on-device operating point. Establish quality and memory at 4K, 8K, 16K, 32K and only then larger windows supported by the exact model.
- Start with one heavy model loaded at a time. Test hot residency vs TTL auto-eviction vs unload/reload. Do not load the same model into both LM Studio and Ollama simultaneously by default.
- Keep embeddings and a small coordinator warm only after observing macOS memory pressure and total service memory.
- Stop on critical memory pressure, repeated OOM, abnormal temperature, unexpected disk exhaustion or unstable runtime.

## 9. Catalogue and research caveats

- Catalogue availability can change; exact tag, artifact, licence and runtime compatibility must be checked at download time.
- Public listing is not installed inventory.
- Download size is not runtime memory. Context length and concurrent request count materially affect capacity.
- "Active parameters" is not total weight storage.
- Tool-use markers in a catalogue do not prove reliable tool calls in this local runtime.
- A model card's benchmark claims are not results on this Mac or on the AI-XPS workload.
- Cloud options remain external processing and may create cost, retention and data-transfer issues.
- No model should be installed merely because it appears in a list. Select a representative model per role and use elimination experiments to minimise downloads.

## 10. Primary references

- LM Studio catalogue: https://lmstudio.ai/models
- LM Studio local catalogue: https://lmstudio.ai/models?channel=local
- LM Studio downloads: https://lmstudio.ai/docs/app/basics/download-model
- LM Studio `lms` CLI: https://lmstudio.ai/docs/cli
- LM Studio model listing API: https://lmstudio.ai/docs/developer/rest/list
- LM Studio model load/TTL/memory estimates: https://lmstudio.ai/docs/cli/local-models/load
- LM Studio headless / llmster: https://lmstudio.ai/docs/developer/core/headless
- Ollama model library: https://ollama.com/search
- Ollama list installed models: https://docs.ollama.com/api/tags
- Ollama running models: https://docs.ollama.com/api/ps
- Ollama tool calling: https://docs.ollama.com/capabilities/tool-calling
- Ollama embeddings: https://docs.ollama.com/capabilities/embeddings
- Ollama vision: https://docs.ollama.com/capabilities/vision
- Ollama cloud model availability: https://github.com/ollama/ollama/blob/main/docs/cloud/models.mdx
