# LLM Inference Benchmark


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

Public repository: [https://github.com/ai-xps/llm-inference-benchmark](https://github.com/ai-xps/llm-inference-benchmark)

A reproducible local benchmark for open-weight language-model inference on Apple Silicon and labelled non-Apple hardware.

This is a systems measurement project. It is a local research and portfolio tool. It is not a hosted service, not a production serving platform, and not a claim that one accelerator family is universally faster than another.

**Reviewing this project?** Start with the [10-minute portfolio review](docs/PORTFOLIO_REVIEW.md). For aim, objectives, scope, and success criteria, read [docs/PROJECT.md](docs/PROJECT.md).

## Aim

Measure practical inference behaviour — time to first token, decode throughput, end-to-end latency, load time, and memory — with documented timing semantics, preserved raw observations, and honest platform labels.

## Objectives

1. Provide one shared typed engine for configuration, running, persistence, statistics, and reporting.
2. Implement a first-class Apple Silicon track using MLX-LM.
3. Implement a first-class non-Apple track using Hugging Face Transformers, with CUDA only when a real device is present.
4. Keep CPU, ROCm, and vLLM paths labelled and optional.
5. Publish only results that were actually measured.

Full objectives, non-goals, and acceptance criteria: [docs/PROJECT.md](docs/PROJECT.md).

The time-bounded [M5 Max High-Memory Research Programme](docs/M5_MAX_RESEARCH_PROGRAMME.md) extends the Apple Silicon track with a 32B capacity ladder, long-horizon stability protocol, domain-diverse workload catalogue and a future agent-shaped inference capacity work package. It preserves the current single-request runner boundary. See [DOMAIN_WORKLOAD_CATALOGUE.md](docs/DOMAIN_WORKLOAD_CATALOGUE.md), the [Qwen3-32B 4-bit config](benchmarks/apple-capacity-qwen3-32b.yaml), the [Qwen3-32B BF16 config](benchmarks/apple-capacity-qwen3-32b-bf16.yaml), the [explicit disk-guarded preparation helper](scripts/prepare_qwen3_32b_apple.py), and the [bounded Apple soak runner](scripts/run_apple_soak.sh).

## Current evidence

Recorded 22–25 December 2026 from real local MLX runs on an Apple M5 Max. Historical 10-run Apple JSONL is preserved. Details: [docs/RESULTS.md](docs/RESULTS.md) and [reports/verification_report.md](reports/verification_report.md).

| Track | Result | What it does not mean |
| --- | --- | --- |
| Unit tests and Ruff after P2 hardening | 56 passed, 4 skipped with reasons; Ruff clean | Not a hardware ranking |
| MLX smoke, Qwen2.5-1.5B-Instruct 4-bit | 4/4 records succeeded | Not a core 8B result |
| Historical Experiment A, Qwen3-8B BF16 / 8-bit / 4-bit, 2048-token prompt, 10 measured runs | 36/36 records succeeded | Not a quality evaluation |
| Historical Experiment B, Qwen3-8B 4-bit, 128 / 2048 / 8192 tokens, 10 measured runs | 36/36 records succeeded | Not a production latency SLO |
| Apple quantisation completion, 30 measured runs | 96/96 records succeeded on 25 December 2026 | Not a CUDA result |
| Apple context-length completion, 30 measured runs | 96/96 records succeeded on 25 December 2026 | Not a production latency SLO |
| NVIDIA CUDA and x86_64 CPU | Colab Tesla T4 smoke and x86_64 CPU smoke JSONL | Smoke evidence only; 8B BF16 OOM on this T4; see [docs/BLOCKERS.md](docs/BLOCKERS.md) |
| AMD ROCm and vLLM | Code, handoff scripts, and skip-not-pass tests ship | Still blocked; no AMD or vLLM host |

Ten measured repetitions are exploratory. Thirty measured repetitions still do not make p95 a production tail-latency claim. Apple unified memory is not NVIDIA VRAM. MLX 4-bit is not bitsandbytes 4-bit.

## What it measures

- Client-observed time to first token
- Runtime-reported prefill throughput, or `null` when the runtime does not expose a defensible boundary
- Client-observed and runtime-reported decode throughput
- End-to-end latency
- Model load time, recorded separately from warm requests
- Process RSS and backend-native memory counters

## Read this first

1. [docs/PROJECT.md](docs/PROJECT.md) — aim, objectives, scope, and success criteria
2. [docs/PORTFOLIO_REVIEW.md](docs/PORTFOLIO_REVIEW.md) — short public walkthrough
3. [docs/RESULTS.md](docs/RESULTS.md) — measured groups from this host
4. [docs/architecture.md](docs/architecture.md) — shared engine and adapters
5. [docs/methodology.md](docs/methodology.md) — models, prompts, and run policy
6. [docs/metrics.md](docs/metrics.md) — timing and memory definitions
7. [docs/limitations.md](docs/limitations.md) — what the numbers cannot support
8. [docs/SETUP.md](docs/SETUP.md) — install, prepare, run, and report
9. [docs/faq.md](docs/faq.md) — comparability and measurement questions
10. [docs/troubleshooting.md](docs/troubleshooting.md) — common failures
11. [docs/decisions/](docs/decisions/) — architecture decision records
12. [docs/verification.md](docs/verification.md) — pointer to executed evidence
13. [docs/READINESS_AUDIT.md](docs/READINESS_AUDIT.md) — P2.1 host and repository audit
14. [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) — current track status
15. [docs/BLOCKERS.md](docs/BLOCKERS.md) — commands and exit codes for unavailable hardware
16. [docs/NVIDIA_HANDOFF.md](docs/NVIDIA_HANDOFF.md) — CUDA commands for a real NVIDIA host
17. [reports/benchmark_report.md](reports/benchmark_report.md) — generated report and charts
18. [reports/verification_report.md](reports/verification_report.md) — original Apple publication evidence
19. [reports/p2_verification_report.md](reports/p2_verification_report.md) — P2 session evidence

## Quick start

Python 3.12 and [uv](https://github.com/astral-sh/uv) are required.

```bash
uv sync --extra dev --extra apple
uv run inference-bench doctor
uv run inference-bench validate-config configs/quick.yaml
uv run pytest
uv run ruff check .
```

Model download is explicit:

```bash
uv run inference-bench prepare-models --profile smoke
uv run inference-bench run --config configs/quick.yaml
uv run inference-bench report
```

`run` never downloads weights. Missing models exit with status 3.

Core Apple experiments:

```bash
uv run inference-bench prepare-models --profile core
uv run inference-bench run --config benchmarks/quantisation.yaml
uv run inference-bench run --config benchmarks/context_length.yaml
uv run inference-bench report
```

## Optional long-horizon Apple Silicon soak

After preparing all model artefacts, run a bounded soak on AC power:

```bash
bash scripts/run_apple_soak.sh --hours 6
# After preparing and reviewing Qwen3-32B artefacts:
bash scripts/run_apple_soak.sh --hours 6 benchmarks/apple-capacity-qwen3-32b.yaml
```

The runner never downloads weights, stops if AC power is lost or free disk falls below its threshold, writes timestamped logs under `logs/apple-soak/`, and can be stopped with Ctrl-C or `touch .stop-apple-soak`.

Prepare the Qwen3-32B artefacts separately and explicitly (the helper checks free disk and the downloaded licence):

```bash
uv run python scripts/prepare_qwen3_32b_apple.py --variant 4bit --confirm-download
uv run inference-bench run --config benchmarks/apple-capacity-qwen3-32b.yaml
# Only after reviewing the 4-bit run and confirming disk/memory headroom:
uv run python scripts/prepare_qwen3_32b_apple.py --variant bf16
uv run inference-bench run --config benchmarks/apple-capacity-qwen3-32b-bf16.yaml
```

## Hardware status

Read [reports/verification_report.md](reports/verification_report.md) for the commands that were actually executed on the publishing host.

- Apple Silicon MLX: validated by real smoke, quantisation, and context-length runs on this M5 Max
- NVIDIA CUDA: Colab Tesla T4 smoke JSONL exists for Qwen2.5-1.5B BF16 and Qwen3-8B NF4/INT8. Qwen3-8B BF16 OOMed on that 15 GB T4. The 30-run core matrix is still pending.
- AMD ROCm and vLLM: labelled adapters ship; they are not claimed as tested without hardware evidence
- x86_64 CPU: Colab `x86_64` smoke JSONL exists. This Mac remains arm64 and is not itself an x86_64 baseline.
- Cross-platform completion is not claimed. See [docs/BLOCKERS.md](docs/BLOCKERS.md)

## Licence

Repository code: MIT. Model weights keep their own licences, recorded in [configs/models.yaml](configs/models.yaml). Weights are not committed.


## Enterprise local AI systems programme

The M5 Max workstream now includes the enterprise local AI architecture, five candidate model profiles, workload orchestration patterns, security/economics controls and the cross-portfolio Cursor implementation brief.

- [M5 Max Enterprise Local AI Systems Playbook](docs/M5_MAX_ENTERPRISE_LOCAL_AI_PLAYBOOK.md)
- [Five-profile model manifest (design-only)](research/local_ai_model_profiles.yaml)
- [Cursor Master Prompt — M5 Max Enterprise Local AI Systems](prompts/CURSOR_MASTER_PROMPT_M5_MAX_ENTERPRISE_LOCAL_AI.md)
- [M5 Max High-Memory Research Programme](docs/M5_MAX_RESEARCH_PROGRAMME.md)
- [Domain Workload Catalogue](docs/DOMAIN_WORKLOAD_CATALOGUE.md)

The five models are research candidates, not verified winners. The current inference runner remains single-request; model serving, residency and multi-agent orchestration require separate implementations and measurements.


## LM Studio and Ollama model constellation

The five original anchor profiles now expand into a 24-role candidate constellation and 100 enterprise scenarios. The public catalogues are discovery sources; the script reads the actual local inventory.

- [LM Studio + Ollama model catalogue and role constellation](docs/LOCAL_MODEL_CATALOGUE_AND_CONSTELLATION.md)
- [100 enterprise scenarios and evaluation contracts](docs/100_ENTERPRISE_SCENARIOS.md)
- [96-hour test campaign](docs/96_HOUR_MODEL_CONSTELLATION_TEST_CAMPAIGN.md)
- [Read-only local runtime inventory script](scripts/discover_local_model_runtimes.py)
- [24-role candidate registry (design-only)](research/model_constellation_registry.yaml)
- [Cursor master prompt — full expanded instructions](prompts/CURSOR_MASTER_PROMPT_M5_MAX_ENTERPRISE_LOCAL_AI.md)

Inventory command: `python scripts/discover_local_model_runtimes.py --output-dir artifacts/local-model-inventory`

Day 1 local evidence: [docs/DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md](docs/DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md)

Day 2–4 local evidence: [docs/DAY2_DAY4_CONSTELLATION_EVIDENCE.md](docs/DAY2_DAY4_CONSTELLATION_EVIDENCE.md)

The scenario fit scores are hypotheses, not results. The inventory utility does not download or load models. Day 1 later ran a separate small-model compatibility smoke of already installed artefacts. Days 2–4 downloaded six approved models and ran screening, contract smoke, bounded orchestration and an indicative runtime comparison. No role is approved.
