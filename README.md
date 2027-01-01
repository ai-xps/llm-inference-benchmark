# LLM Inference Benchmark


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

Expert Health Systems: this repository remains a separate inference measurement lab. See [docs/expert-health-systems/README.md](docs/expert-health-systems/README.md).

Public repository: [https://github.com/ai-xps/llm-inference-benchmark](https://github.com/ai-xps/llm-inference-benchmark)

A reproducible local benchmark for open-weight language-model inference on Apple Silicon and labelled non-Apple hardware.

This is a systems measurement project. It is a local research and portfolio tool. It is not a hosted service, not a production serving platform, and not a claim that one accelerator family is universally faster than another.

**Reviewing this project?** Start with the [live host walkthrough](https://ai-xps.github.io/llm-inference-benchmark/) or the [10-minute portfolio review](docs/PORTFOLIO_REVIEW.md). For aim, objectives, scope, and success criteria, read [docs/PROJECT.md](docs/PROJECT.md).

## Aim

Measure practical inference behaviour — time to first token, decode throughput, end-to-end latency, load time, and memory — with documented timing semantics, preserved raw observations, and honest platform labels.

## Objectives

1. Provide one shared typed engine for configuration, running, persistence, statistics, and reporting.
2. Implement a first-class Apple Silicon track using MLX-LM.
3. Implement a first-class non-Apple track using Hugging Face Transformers, with CUDA only when a real device is present.
4. Keep CPU, ROCm, and vLLM paths labelled and optional.
5. Publish only results that were actually measured.

Full objectives, non-goals, and acceptance criteria: [docs/PROJECT.md](docs/PROJECT.md).

## Current evidence

Recorded 22–25 December 2026 from real local MLX runs on an Apple M5 Max, and 31 December 2026 from real local CUDA runs on an NVIDIA RTX 5060 Laptop GPU (8 GB, Windows 11). Historical 10-run Apple JSONL is preserved. Details: [docs/RESULTS.md](docs/RESULTS.md) and [reports/verification_report.md](reports/verification_report.md).

| Track | Result | What it does not mean |
| --- | --- | --- |
| Unit tests and Ruff after P2 hardening | 56 passed, 4 skipped with reasons; Ruff clean | Not a hardware ranking |
| MLX smoke, Qwen2.5-1.5B-Instruct 4-bit | 4/4 records succeeded | Not a core 8B result |
| Historical Experiment A, Qwen3-8B BF16 / 8-bit / 4-bit, 2048-token prompt, 10 measured runs | 36/36 records succeeded | Not a quality evaluation |
| Historical Experiment B, Qwen3-8B 4-bit, 128 / 2048 / 8192 tokens, 10 measured runs | 36/36 records succeeded | Not a production latency SLO |
| Apple quantisation completion, 30 measured runs | 96/96 records succeeded on 25 December 2026 | Not a CUDA result |
| Apple context-length completion, 30 measured runs | 96/96 records succeeded on 25 December 2026 | Not a production latency SLO |
| NVIDIA CUDA and x86_64 CPU | Colab Tesla T4 smoke and x86_64 CPU smoke JSONL | Smoke evidence only; 8B BF16 OOM on this T4; see [docs/BLOCKERS.md](docs/BLOCKERS.md) |
| RTX 5060 context length, NF4, 30 measured runs | 64/96 records succeeded on 31 December 2026; every 8192-token record OOMed and is preserved | Not evidence that 8 GB VRAM handles long contexts |
| RTX 5060 quantisation, INT8 + NF4, 30 measured runs | 64/64 records succeeded; INT8 spilled past the 8 GB device and decoded at 0.34 tok/s; 8B BF16 failed to load | Not a general INT8 verdict and not a BF16 measurement |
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

## Hardware status

Read [reports/verification_report.md](reports/verification_report.md) for the commands that were actually executed on the publishing host.

- Apple Silicon MLX: validated by real smoke, quantisation, and context-length runs on this M5 Max
- NVIDIA CUDA: Colab Tesla T4 smoke JSONL plus local RTX 5060 Laptop GPU (8 GB, Windows 11) 30-run JSONL for NF4 context length and INT8+NF4 quantisation. Qwen3-8B BF16 OOMed during load on both CUDA hosts, so the BF16 arm of the frozen matrix remains unmeasured.
- AMD ROCm and vLLM: labelled adapters ship; they are not claimed as tested without hardware evidence
- x86_64 CPU: Colab `x86_64` smoke JSONL exists. This Mac remains arm64 and is not itself an x86_64 baseline.
- Cross-platform completion is not claimed. See [docs/BLOCKERS.md](docs/BLOCKERS.md)

## Licence

Repository code: MIT. Model weights keep their own licences, recorded in [configs/models.yaml](configs/models.yaml). Weights are not committed.
