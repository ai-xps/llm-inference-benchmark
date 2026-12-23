#!/usr/bin/env bash
set -euo pipefail
uv run pytest
uv run ruff check .
uv run inference-bench doctor
uv run inference-bench validate-config configs/quick.yaml
