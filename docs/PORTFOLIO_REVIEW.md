# 10-minute portfolio review

This page is the short public walkthrough. It is written so a reviewer can see the aim, the evidence, and the limits without running the code first.

## What to look at

1. **Live page.** Host-separated measurements. [https://ai-xps.github.io/llm-inference-benchmark/](https://ai-xps.github.io/llm-inference-benchmark/)
2. **Aim.** Measure local inference with documented timing and preserved raw records. [PROJECT.md](PROJECT.md)
3. **Architecture.** Shared runner, hardware adapters, append-only JSONL. [architecture.md](architecture.md)
4. **Results.** Real MLX smoke, quantisation, and context-length runs. [RESULTS.md](RESULTS.md)
5. **Limits.** Unified memory is not VRAM. Ten-run and 30-run p95 figures remain exploratory. [limitations.md](limitations.md)
6. **Evidence.** Commands that actually ran. [../reports/verification_report.md](../reports/verification_report.md)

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
- Historical Experiment A: Qwen3-8B BF16, 8-bit, and 4-bit at a 2048-token prompt, 36/36 records succeeded
- Historical Experiment B: Qwen3-8B MLX 4-bit at 128, 2048, and 8192 requested tokens, 36/36 records succeeded
- 25 December 2026 quantisation completion: 96/96 records, 30 measured runs per cell. Median client decode about 32.6 tok/s at BF16, 60.0 tok/s at 8-bit, and 102.3 tok/s at 4-bit
- 25 December 2026 context-length completion: 96/96 records. Median TTFT rose from about 55 ms at 128 tokens to about 2751 ms at 8192 tokens

From 31 December 2026 on a local NVIDIA RTX 5060 Laptop GPU (8 GB VRAM, Windows 11):

- Smokes: 1.5B BF16, 8B NF4, and 8B INT8 all succeeded; 8B BF16 failed to load and the OOM is preserved
- Context length, NF4, 30 measured runs: 128 and 2048 tokens succeeded; every 8192-token record OOMed
- Quantisation, 30 measured runs: NF4 decoded at about 12.2 tok/s inside 8 GB; INT8 spilled past the device into shared memory and decoded at about 0.34 tok/s

These figures are host-specific. They are not a universal Apple-versus-NVIDIA ranking, and the RTX 5060 numbers are a memory-saturated 8 GB laptop result, not a data-centre CUDA result.

## What a reviewer should not conclude

- That the 1.5B smoke throughput is a core 8B result
- That MLX 4-bit is the same artefact as bitsandbytes 4-bit
- That Apple unified-memory counters can be plotted as NVIDIA VRAM
- That ten or thirty runs establish a production p95 latency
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
