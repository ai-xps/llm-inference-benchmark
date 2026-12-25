# M5 Max High-Memory Research Programme

**Parent:** LLM Inference Benchmark — Cross-Platform  
**Role:** time-bounded Apple Silicon research workstream  
**Hardware:** Apple M5 Max, 128 GB unified memory (usable capacity is lower after macOS and other processes)  
**Status:** protocol and initial capacity config proposed; large-model and long-horizon runs require local execution  
**Primary principle:** measure useful workload capacity; never allocate dummy memory merely to make the memory graph look full.

## 1. Research question

What additional, reproducible AI systems capability does a 128 GB Apple Silicon workstation provide over a 32 GB development machine, and which workloads justify local execution rather than an NVIDIA workstation or cloud service?

This is not a contest to consume 120 GB. The goal is to establish real workload envelopes, memory headroom, throughput, latency, stability, quality and operational cost. Preserve at least 15–20 GB of practical headroom for macOS, file cache, background processes and transient allocations unless a specific controlled capacity-boundary experiment explicitly tests closer to the limit.

## 2. Portfolio boundary

This workstream extends this repository. It does not create a second inference framework and does not absorb neighbouring projects.

- **Inference and runtime measurements:** this repository, \`ai-xps/llm-inference-benchmark\`.
- **Agent quality, tool-use reliability and multi-agent task success:** Agent Reliability Benchmark.
- **Evidence-grounded multi-agent application and human review:** EvidenceOps.
- **Fine-tuning and adaptation:** QLoRA Model Adaptation Lab.
- **Clinical terminology and healthcare retrieval:** HIP / CTKG.

This repository may measure the inference capacity required by agent workloads (model residency, per-agent latency, aggregate throughput, memory pressure). It must not claim to evaluate agent reasoning quality or end-to-end agent reliability unless the separate reliability benchmark supplies those results.

## 3. Work packages

### WP0 — Reproduce and freeze the existing baseline

1. Re-run the existing unit tests, Ruff, doctor and config validation.
2. Preserve historical JSONL and reports unchanged.
3. Record the exact Git SHA, dirty-tree state, macOS build, MLX / MLX-LM versions, model revision, storage free space, power state and host memory.
4. Reproduce the existing Qwen3-8B quantisation and context baselines before adding new models.
5. Do not compare a new run directly with historical data unless the protocol and metric definitions match.

Existing 30-run Apple quantisation and context experiments are useful baselines, not long-tail production evidence. A 30-run p95 remains exploratory; use at least 100 measured observations per comparison cell before discussing tail latency, and still label the host/workload limitations.

### WP1 — Model capacity ladder

Use a model-size ladder with pinned revisions and explicit licences. The first additional candidate is Qwen3-32B, revision \`9216db5781bf21249d130ec9da846c4624c16137\`. The model card describes 32.8B parameters and a native 32,768-token context; the cited research paper records the model revision and Apache-2.0 licence. Verify the model card and licence again at preparation time.

Run these variants where they can be prepared safely:

- Qwen3-8B: BF16, MLX affine 8-bit, MLX affine 4-bit (existing baseline).
- Qwen3-14B: 4-bit initially; add other formats only after a disk and memory estimate.
- Qwen3-32B: BF16 and 4-bit in the supplied capacity config; 8-bit is a follow-on if conversion/storage budget permits.
- Larger 70B-class models are a stretch goal, not a prerequisite. A 72B BF16 source checkpoint is larger than the machine's unified memory before runtime overhead and is not a sensible first local target. Only investigate a quantised GGUF/Metal path after confirming licence, pinned artifact hash, engine compatibility and sufficient disk; keep it explicitly separate from the MLX-LM comparison.

Do not download or convert all variants blindly. Check free disk first. Keep source checkpoints and converted artifacts outside Git. Model downloads are explicit and must never be triggered by \`run\`.

### WP2 — Context and memory envelope

For models that support the requested lengths, measure 2K, 8K, 16K, 32K and (only where supported by the model and positional-encoding configuration) 64K/128K. Qwen3-32B's native context is 32K; do not silently extrapolate beyond it. If testing YaRN or another extension, create a separately named configuration and report it as an extended-context experiment.

Record per request:
- MLX active, cache and peak memory (where exposed);
- process RSS and system available memory;
- macOS memory pressure;
- load time, TTFT, end-to-end latency, generated tokens and throughput;
- prompt and token-ID hashes, actual token count, model/config revision;
- failures, timeouts, OOMs and cancellations.

Memory counters are not interchangeable. Apple unified memory is not dedicated VRAM. Never sum MLX allocator, process RSS and system memory as if they were disjoint allocations.

### WP3 — Long-horizon stability and thermal behaviour

The supplied \`scripts/run_apple_soak.sh\` runs existing, validated configurations in bounded cycles. Default duration is six hours. Longer 12–24-hour runs should follow a successful shorter soak and a human review of logs, free disk and memory-pressure behaviour. Multi-day operation is not a default target: run it only to answer a specific stability question, with an operator present and explicit stop criteria.

Measure:
- throughput and TTFT drift by cycle;
- memory growth / leaks and model reload behaviour;
- failures, retries and recovery;
- available system memory and memory pressure;
- CPU thermal pressure indicators when macOS exposes them;
- disk growth and result integrity.

Do not disable OS protections, force memory allocation, suppress thermal management or modify persistent sleep settings. Keep the Mac on AC, on a hard ventilated surface, with vents unobstructed. Stop on sustained critical memory pressure, repeated OOM, abnormal heat, unexpected disk exhaustion or system instability. Preserve partial raw results.

### WP4 — Multi-model residency and agent-shaped inference

The current runner deliberately supports \`concurrency=1\`; it cannot honestly claim multi-agent load testing. Treat this as an explicit future implementation package, not a YAML setting to bypass.

Design a separate, opt-in multi-model harness with:
- one model serving as planner / coordinator;
- specialist workers for retrieval synthesis, code analysis, numerical reasoning and critique;
- bounded queues and per-agent timeouts;
- explicit model residency and unload policies;
- sequential, fan-out/fan-in and bounded-parallel execution modes;
- a deterministic mock-tool mode and a real local-model mode;
- request IDs, parent/child trace IDs and per-agent model/config provenance.

Measure aggregate tokens/s, per-agent TTFT and latency, queue wait, peak memory, model-load churn, failure rate and recovery. Keep agent task quality and tool correctness in the Agent Reliability Benchmark / EvidenceOps. Do not call concurrent model instances “agents” unless there is an actual orchestrator, bounded roles, tool contracts and traceable task execution.

### WP5 — Domain-diverse workload suite

Build a versioned workload catalogue across finance, legal, software engineering, scientific research, public-sector policy, energy/climate and healthcare. Use public datasets only after verifying the dataset card, source terms, licence, permitted use, attribution and redistribution restrictions. Start with small, stratified, immutable subsets; preserve source IDs and hashes. Do not commit raw datasets, copyrighted documents or personal data.

The first candidate sources and gates are in [DOMAIN_WORKLOAD_CATALOGUE.md](DOMAIN_WORKLOAD_CATALOGUE.md). The same prompts and source records must be used across model/runtime comparisons. Separate:
- **systems workload:** token lengths, context, output caps, concurrency and throughput;
- **task quality:** exact-match / numeric accuracy / extraction F1 / citation support / human review, owned by a task-specific evaluation;
- **agent reliability:** tool correctness, completion, recovery and safety, owned by the agent benchmark.

Do not use benchmark test labels for prompt tuning, fine-tuning or model selection. Keep train/dev/test boundaries intact.

### WP6 — Portfolio integration

Publish:
- a reproducible benchmark report with raw JSONL and environment snapshots;
- a capacity-envelope chart (model format × context × memory × throughput);
- a long-horizon stability report;
- a dataset/workload card for every corpus;
- an agent-shaped inference capacity report once the harness exists;
- a deployment decision matrix for Apple Silicon, NVIDIA and cloud;
- limitations, failures and cost/energy assumptions.

The CV claim should be about designing and executing a reproducible, hardware-aware inference study—not “using 120 GB” or “running the biggest model”.

## 4. Initial 32B configuration

\`benchmarks/apple-capacity-qwen3-32b.yaml\` is an opt-in first capacity experiment. It compares BF16 and 4-bit Qwen3-32B at 2K, 8K, 16K and 32K contexts, with two warm-ups and ten measured repetitions per cell. It will fail clearly if the local MLX artifacts are absent. It does not download models.

Before running it:
1. Confirm adequate disk space (allow for the source checkpoint plus converted variants and temporary files; 150 GB free is a prudent initial floor, more if retaining multiple variants).
2. Verify the exact model revision and licence.
3. Prepare the source and MLX artifacts with the explicit, disk-guarded helper: `uv run python scripts/prepare_qwen3_32b_apple.py --variant 4bit --confirm-download`.
4. Run the 4-bit config first: `uv run inference-bench run --config benchmarks/apple-capacity-qwen3-32b.yaml`.
5. Only if the first run is stable and at least 150 GiB free disk was available for conversion, prepare BF16 with `uv run python scripts/prepare_qwen3_32b_apple.py --variant bf16` and run `uv run inference-bench run --config benchmarks/apple-capacity-qwen3-32b-bf16.yaml`.
6. Preserve OOM and failed runs; do not silently drop them.

The 32B config is intentionally not included in the default soak script until its artifacts have been prepared and its first run has been reviewed. Pass the appropriate 32B config explicitly to the soak script only after the first standalone run has been reviewed.

## 5. Acceptance criteria

This programme is complete only when:
- existing baseline results remain immutable;
- 32B BF16 and 4-bit runs are reproduced or documented as blocked with evidence;
- context and memory curves are generated from raw runs;
- at least one bounded 6-hour soak completes with no unexplained result loss;
- a 12–24-hour soak is attempted only if justified by the first run;
- domain workload manifests contain source, licence, revision, hash, split and sampling method;
- agent-shaped load tests are not claimed until a real bounded orchestrator and concurrent execution path exist;
- all comparisons declare eligibility and known confounders;
- README, project docs and portfolio review distinguish measured, implemented, planned and blocked work.

## 6. Explicit non-goals and safety

- No artificial RAM filling or memory pressure games.
- No automatic cloud GPU rental or paid API calls.
- No automatic model download from the benchmark runner.
- No patient-identifiable, confidential, private or unlicensed data.
- No production p95 claims from small samples.
- No clinical, legal or financial advice claims from domain benchmark results.
- No cross-platform ranking that ignores model format, runtime, hardware and workload differences.
- No claim of multi-agent capability from concurrent single-model requests alone.
