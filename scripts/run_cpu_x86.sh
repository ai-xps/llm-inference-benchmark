#!/usr/bin/env bash
set -euo pipefail
# x86_64 CPU smoke only. Apple arm64 CPU mode is not a substitute.
arch="$(uname -m)"
if [[ "${arch}" != "x86_64" && "${arch}" != "amd64" ]]; then
  echo "refusing CPU x86_64 baseline on architecture ${arch}" >&2
  exit 2
fi
uv run inference-bench doctor --backend cpu
uv run inference-bench validate-config configs/cpu-quick.yaml
if [[ ! -d models/Qwen2.5-1.5B-Instruct ]]; then
  echo "missing models/Qwen2.5-1.5B-Instruct; copy the pinned snapshot or run prepare-models after approval" >&2
  exit 3
fi
uv run inference-bench run --config configs/cpu-quick.yaml
