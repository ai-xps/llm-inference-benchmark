# Setup and reproduction

Python 3.12 and [uv](https://github.com/astral-sh/uv) are required. The lockfile is `uv.lock`.

## Install

Apple Silicon:

```bash
uv sync --extra dev --extra apple
```

CPU Transformers, if that extra is needed:

```bash
uv sync --extra dev --extra cpu
```

CUDA extras exist for a verified NVIDIA host. This publishing Mac does not install that path locally. Colab T4 smoke evidence is recorded in [BLOCKERS.md](BLOCKERS.md) and [RESULTS.md](RESULTS.md).

x86_64 CPU smoke:

```bash
bash scripts/run_cpu_x86.sh
```

That script exits 2 on arm64.

## Inspect the host

```bash
uv run inference-bench doctor
uv run inference-bench doctor --backend mlx
uv run inference-bench list-configs
uv run inference-bench validate-config configs/quick.yaml
```

`doctor --backend transformers` exits 2 when CUDA is unavailable. Importing PyTorch is not enough.

## Tests

```bash
uv run pytest
uv run ruff check .
```

Integration tests skip with a reason when the required runtime, device, or weights are absent. A skip is not a pass for that platform.

## Prepare weights

Download is explicit and pinned:

```bash
uv run inference-bench prepare-models --profile smoke
uv run inference-bench prepare-models --profile core
```

`run` never downloads. Missing weights exit 3. Converted MLX directories are left untouched if they already exist.

## Run

```bash
uv run inference-bench run --config configs/quick.yaml
uv run inference-bench run --config benchmarks/quantisation.yaml
uv run inference-bench run --config benchmarks/context_length.yaml
```

Optional helper scripts live in `scripts/`. They call the same CLI.

## Report

```bash
uv run inference-bench report
```

The report reads `results/raw/**/*.jsonl` and writes:

- `results/processed/<experiment_id>/summary.json`
- `results/processed/<experiment_id>/summary.csv`
- `reports/figures/*.png`
- `reports/benchmark_report.md`

## What git contains

Committed: source, tests, configs, docs, lockfile, raw JSONL, processed summaries, figures, and reports.

Not committed: `.venv`, model weights, Hugging Face caches, and local secrets.
