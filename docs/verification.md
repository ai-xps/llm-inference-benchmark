# Verification

The original Apple publication evidence is in [../reports/verification_report.md](../reports/verification_report.md).

The P2 session evidence is in [../reports/p2_verification_report.md](../reports/p2_verification_report.md). Blocker command output is in [BLOCKERS.md](BLOCKERS.md).

A skip is not a pass. NVIDIA CUDA and x86_64 CPU smoke JSONL now exist from a Colab T4 VM. AMD ROCm and vLLM remain blocked. The publishing Mac still has no local CUDA or x86_64 CPU.

Public CI installs the `dev` extra only. The ROCm label tests inject a fake HIP torch so they still run when PyTorch is absent. They do not claim a ROCm hardware run.
