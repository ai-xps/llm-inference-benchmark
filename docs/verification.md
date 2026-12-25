# Verification

The original Apple publication evidence is in [../reports/verification_report.md](../reports/verification_report.md).

The P2 session evidence is in [../reports/p2_verification_report.md](../reports/p2_verification_report.md). Blocker command output is in [BLOCKERS.md](BLOCKERS.md).

A skip is not a pass. NVIDIA CUDA and x86_64 CPU smoke JSONL now exist from a Colab T4 VM. AMD ROCm and vLLM remain blocked. The publishing Mac still has no local CUDA or x86_64 CPU.

## 25 December 2026 Apple completion

```text
uv run inference-bench validate-config benchmarks/quantisation-apple-completion.yaml
valid: quantisation-apple-completion backend=mlx

uv run inference-bench run --config benchmarks/quantisation-apple-completion.yaml
successes 96
failures 0
jsonl results/raw/quantisation-apple-completion/20261225T201419Z_4667066c8c86.jsonl

uv run inference-bench validate-config benchmarks/context-length-apple-completion.yaml
valid: context-length-apple-completion backend=mlx

uv run inference-bench run --config benchmarks/context-length-apple-completion.yaml
successes 96
failures 0
jsonl results/raw/context-length-apple-completion/20261225T201744Z_49321758ac83.jsonl
```

Historical 10-run Apple JSONL was not rewritten. CUDA 30-run configs remain unexecuted.

Public CI installs the `dev` extra only. The ROCm label tests inject a fake HIP torch so they still run when PyTorch is absent. They do not claim a ROCm hardware run.
