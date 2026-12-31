# NVIDIA CUDA handoff

This page is the runnable handoff for a genuine NVIDIA host. Executed CUDA evidence is recorded in [RESULTS.md](RESULTS.md) and [BLOCKERS.md](BLOCKERS.md): Colab T4 smokes, and 31 December 2026 local RTX 5060 Laptop GPU (8 GB, Windows 11) runs covering smokes, the frozen 30-run NF4 context-length matrix (8192-token cells OOMed), and a 30-run INT8+NF4 quantisation matrix. The BF16 8B arm has not run on any CUDA host yet.

No paid cloud GPU was booked. An operator must provide a real NVIDIA machine. A 24 GB VRAM host is a sensible target for Qwen3-8B BF16; actual fit depends on context, runtime overhead, and other processes.

## Preconditions

- Linux or another host where `nvidia-smi` works and `torch.cuda.is_available()` is true
- PyTorch HIP/ROCm must be absent; a ROCm host must use backend `rocm`
- Python 3.12 and `uv`
- Local copies of the pinned snapshots, or explicit approval to download them
- bitsandbytes installed through the CUDA extra

Do not change drivers from this repository. Do not rent a GPU unless the operator has authorised the spend.

## Commands

```bash
uv sync --extra dev --extra cuda
uv run inference-bench doctor --backend transformers
uv run inference-bench validate-config configs/cuda-quick.yaml
```

Weights stay out of git. If the pinned directories are not already present, prepare them only after download approval:

```bash
uv run inference-bench prepare-models --profile smoke
uv run inference-bench prepare-models --profile core
```

CUDA uses the Hugging Face source directories, not the MLX conversions:

- smoke: `models/Qwen2.5-1.5B-Instruct`
- core: `models/Qwen3-8B`

Smoke:

```bash
bash scripts/run_cuda.sh
```

Core matrix, two warm-ups and 30 measured runs:

```bash
bash scripts/run_cuda_core.sh
```

The 4-bit cells use bitsandbytes NF4 with double quantisation and BF16 compute. That is not MLX affine 4-bit.

## Acceptance

Record all of the following before claiming NVIDIA validation:

- device name, driver, CUDA runtime, VRAM
- successful smoke JSONL with token-level decode events
- BF16 and at least one explicit low-bit Qwen3-8B cell. On the Colab T4 and the RTX 5060, 1.5B BF16 ran, 8B NF4 and INT8 ran, and 8B BF16 OOMed during load on both.
- failures and OOMs preserved
- memory labelled as CUDA allocated/reserved/VRAM, never Apple unified memory

The low-bit cells are measured at 30 runs on the RTX 5060. Because no CUDA host has loaded Qwen3-8B BF16, full NVIDIA validation of the three-arm matrix remains unclaimed; a roughly 24 GB VRAM host is still the sensible target for that arm.
