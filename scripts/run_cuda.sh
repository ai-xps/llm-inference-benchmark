#!/usr/bin/env bash
set -euo pipefail
uv run inference-bench doctor --backend transformers
echo "CUDA experiments require a verified NVIDIA host, local weights, and a CUDA config."
echo "This script does not rent cloud GPUs."
