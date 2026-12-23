# LLM Inference Benchmark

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

## Current evidence

Recorded 22–23 December 2026 from real local MLX runs on an Apple M5 Max. Details: [docs/RESULTS.md](docs/RESULTS.md) and [reports/verification_report.md](reports/verification_report.md).

| Track | Result | What it does not mean |
| --- | --- | --- |
| Unit tests and Ruff | 36 passed, 4 skipped with reasons; Ruff clean | Not a hardware ranking |
| MLX smoke, Qwen2.5-1.5B-Instruct 4-bit | 4/4 records succeeded | Not a core 8B result |
| Experiment A, Qwen3-8B BF16 / 8-bit / 4-bit, 2048-token prompt | 36/36 records succeeded | Not a quality evaluation |
| Experiment B, Qwen3-8B 4-bit, 128 / 2048 / 8192 tokens | 36/36 records succeeded | Not a production latency SLO |
| NVIDIA CUDA, AMD ROCm, vLLM | Code and skip-not-pass tests ship | Not hardware-validated on this Mac |

Ten measured repetitions are exploratory. Apple unified memory is not NVIDIA VRAM. MLX 4-bit is not bitsandbytes 4-bit.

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
13. [reports/benchmark_report.md](reports/benchmark_report.md) — generated report and charts
14. [reports/verification_report.md](reports/verification_report.md) — commands actually executed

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
- NVIDIA CUDA: code and mocked timing tests ship; hardware validation stays pending until a real NVIDIA run
- AMD ROCm and vLLM: detection and adapters ship; they are not claimed as tested without hardware evidence
- CPU Transformers: the backend is labelled CPU; a CPU generation smoke was not part of the Apple working gate

## Licence

Repository code: MIT. Model weights keep their own licences, recorded in [configs/models.yaml](configs/models.yaml). Weights are not committed.
