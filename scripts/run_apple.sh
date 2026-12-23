#!/usr/bin/env bash
set -euo pipefail
uv run inference-bench doctor --backend mlx
uv run inference-bench run --config configs/quick.yaml
uv run inference-bench run --config benchmarks/quantisation.yaml
uv run inference-bench run --config benchmarks/context_length.yaml
uv run inference-bench report
