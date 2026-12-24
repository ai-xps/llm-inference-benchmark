#!/usr/bin/env bash
set -euo pipefail
# Core CUDA matrix. Requires a verified NVIDIA host, local Qwen3-8B weights, and bitsandbytes.
uv run inference-bench doctor --backend transformers
uv run inference-bench validate-config benchmarks/cuda_quantisation.yaml
uv run inference-bench validate-config benchmarks/cuda_context_length.yaml
if [[ ! -d models/Qwen3-8B ]]; then
  echo "missing models/Qwen3-8B; copy the pinned snapshot or run prepare-models after approval" >&2
  exit 3
fi
uv run python -c "import bitsandbytes, torch; assert torch.cuda.is_available(); assert not getattr(torch.version, 'hip', None)"
uv run inference-bench run --config benchmarks/cuda_quantisation.yaml
uv run inference-bench run --config benchmarks/cuda_context_length.yaml
uv run inference-bench report
