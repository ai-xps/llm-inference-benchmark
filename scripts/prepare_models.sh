#!/usr/bin/env bash
set -euo pipefail
profile="${1:-smoke}"
uv run inference-bench prepare-models --profile "${profile}"
