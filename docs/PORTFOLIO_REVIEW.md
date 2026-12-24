# 10-minute portfolio review

This page is the short public walkthrough. It is written so a reviewer can see the aim, the evidence, and the limits without running the code first.

## What to look at

1. **Aim.** Measure local inference with documented timing and preserved raw records. [PROJECT.md](PROJECT.md)
2. **Architecture.** Shared runner, hardware adapters, append-only JSONL. [architecture.md](architecture.md)
3. **Results.** Real MLX smoke, quantisation, and context-length runs. [RESULTS.md](RESULTS.md)
4. **Limits.** Unified memory is not VRAM. Ten runs are exploratory. [limitations.md](limitations.md)
5. **Evidence.** Commands that actually ran. [../reports/verification_report.md](../reports/verification_report.md)

## What was built

A local Python 3.12 package and CLI, `inference-bench`:

- loads YAML experiment configs
- inspects the host without storing serial numbers
- downloads pinned weights only through `prepare-models`
- runs warm-up and measured generations through a backend adapter
- writes append-only JSONL and an environment snapshot
- aggregates successful measured runs and draws charts from those summaries

Adapters:

- **MLX** — Apple Silicon unified memory
- **Transformers CUDA** — used only when a real CUDA device is present
- **CPU** — Transformers forced onto CPU and labelled CPU
- **ROCm** — HIP devices labelled ROCm, not NVIDIA CUDA
- **vLLM** — optional serving path, never started automatically

## What the latest runs show

From 22–23 December 2026 on an Apple M5 Max:

- Tests: unit suite passed; MLX integration smoke passed; CUDA, ROCm, CPU generation, and vLLM tests skipped with reasons
- Smoke: Qwen2.5-1.5B-Instruct MLX 4-bit, 4/4 records succeeded
- Experiment A: Qwen3-8B BF16, 8-bit, and 4-bit at a 2048-token prompt, 36/36 records succeeded
- Experiment B: Qwen3-8B MLX 4-bit at 128, 2048, and 8192 requested tokens, 36/36 records succeeded
- On the 2048-token 8B matrix, median client decode was about 32.6 tok/s at BF16, 59.5 tok/s at 8-bit, and 100.7 tok/s at 4-bit
- On the 4-bit context matrix, median TTFT rose from about 55 ms at 128 tokens to about 3033 ms at 8192 tokens

These figures are host-specific. They are not a universal Apple-versus-NVIDIA ranking.

## What a reviewer should not conclude

- That the 1.5B smoke throughput is a core 8B result
- That MLX 4-bit is the same artefact as bitsandbytes 4-bit
- That Apple unified-memory counters can be plotted as NVIDIA VRAM
- That ten runs establish a production p95 latency
- That CUDA, x86_64 CPU, ROCm, or vLLM were hardware-validated on this Mac
- That this benchmark evaluates answer quality

## How to reproduce

```bash
uv sync --extra dev --extra apple
uv run pytest
uv run ruff check .
uv run inference-bench doctor --backend mlx
uv run inference-bench prepare-models --profile smoke
uv run inference-bench run --config configs/quick.yaml
uv run inference-bench prepare-models --profile core
uv run inference-bench run --config benchmarks/quantisation.yaml
uv run inference-bench run --config benchmarks/context_length.yaml
uv run inference-bench report
```

Weights are not in git. A clean clone can run unit tests without model downloads. Hardware runs need the explicit prepare step.

## Neighbouring public repositories

This project sits with the other public `ai-xps` engineering labs. Those repositories have their own aims and evidence. This benchmark does not reuse their scores.
