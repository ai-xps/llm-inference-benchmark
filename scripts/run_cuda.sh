#!/usr/bin/env bash
set -euo pipefail
# Genuine NVIDIA smoke. This script never rents a GPU and never downloads weights.
uv run inference-bench doctor --backend transformers
uv run inference-bench validate-config configs/cuda-quick.yaml
if [[ ! -d models/Qwen2.5-1.5B-Instruct ]]; then
  echo "missing models/Qwen2.5-1.5B-Instruct; copy the pinned snapshot or run prepare-models after approval" >&2
  exit 3
fi
uv run inference-bench run --config configs/cuda-quick.yaml
