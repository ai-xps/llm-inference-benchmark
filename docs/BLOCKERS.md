# Blockers

Updated 31 December 2026 after local NVIDIA RTX 5060 Laptop GPU (8 GB) runs on Windows 11. Earlier Colab T4 and x86_64 evidence from 23 December 2026 is unchanged below.

## Local RTX 5060 runs — 31 December 2026

A local Windows 11 laptop with an NVIDIA GeForce RTX 5060 Laptop GPU (7.96 GiB VRAM, driver 610.74, CUDA runtime 12.8, torch 2.11.0+cu128) executed the CUDA track natively. `torch.cuda.is_available()` was true. PyPI Windows torch wheels are CPU-only, so `pyproject.toml` pins torch to the cu128 PyTorch index on `win32`.

Executed, with all raw records preserved:

- 1.5B BF16 smoke, 8B NF4 probe, 8B INT8 probe — all succeeded
- `benchmarks/cuda_context_length.yaml` (frozen 30-run NF4 matrix) — `ctx-128` and `ctx-2048` succeeded 30/30; every `ctx-8192` record failed with CUDA OOM and the failures are in the JSONL
- `benchmarks/cuda_quantisation_8gb.yaml` (INT8 + NF4 arms of the frozen matrix, 30 measured runs each) — 64/64 records succeeded; the INT8 arm spilled past the 8 GB device (median CUDA peak 10.43 GB, median decode 0.34 tok/s)

Failed, with evidence preserved:

- Qwen3-8B BF16 would not load: both the probe config and the BF16 arm of the frozen `benchmarks/cuda_quantisation.yaml` OOMed during weight load, which aborts that three-arm experiment before any JSONL row. See [../reports/cuda_8b_bf16_oom_rtx5060.txt](../reports/cuda_8b_bf16_oom_rtx5060.txt).

Tables: [RESULTS.md](RESULTS.md).

## Cleared mandatory gates

### P2.4 NVIDIA CUDA smoke — executed

A free Colab Tesla T4 runtime was allocated after Google sign-in. `nvidia-smi` reported Tesla T4, driver 580.82.07, CUDA 13.0, 15360 MiB. `torch.cuda.is_available()` was true. HIP was absent.

```text
uv run inference-bench doctor --backend transformers
backend=transformers available=True reason=CUDA device detected: Tesla T4
exit 0

uv run inference-bench run --config configs/cuda-quick.yaml
experiment_id smoke-cuda
successes 4
failures 0
```

Raw file: `results/raw/smoke-cuda/20261223T154908Z_23378d362d85.jsonl`

Qwen3-8B bitsandbytes NF4 and INT8 smokes also completed on the same T4. Qwen3-8B BF16 did not fit. See [../reports/cuda_8b_bf16_oom.txt](../reports/cuda_8b_bf16_oom.txt).

### P2.5 x86_64 CPU smoke — executed

The same Colab VM reported `uname -m` = `x86_64` and CPU model `Intel(R) Xeon(R) CPU @ 2.00GHz`. The CPU backend recorded `runtime_versions.device=cpu` and `accelerator_name=cpu`. A Tesla T4 was present on the VM, and the CPU path did not use it.

```text
bash scripts/run_cpu_x86.sh
backend=cpu
successes 4
failures 0
```

Raw file: `results/raw/smoke-cpu/20261223T155108Z_408fbec62996.jsonl`

This is a genuine x86_64 CPU generation smoke on a 2-vCPU Colab host. It is not a dedicated CPU workstation result.

## Remaining limits

| Item | Status |
| --- | --- |
| Qwen3-8B BF16 on CUDA | failed during load with CUDA OOM on the 14.56 GiB T4 and on the 7.96 GiB RTX 5060; no measured BF16 8B CUDA cell exists |
| Frozen 30-run CUDA core matrix | `cuda_context_length.yaml` executed on the RTX 5060 with every `ctx-8192` record an OOM; `cuda_quantisation.yaml` aborts on its BF16 arm, so INT8 and NF4 ran as `cuda_quantisation_8gb.yaml` |
| Frozen 30-run Apple completion configs | executed 25 December 2026; historical 10-run JSONL remains unchanged |
| AMD ROCm | still blocked; no AMD host |
| vLLM | still blocked; not installed on the measured hosts |
| llama.cpp | still blocked; no same-GGUF Metal and CUDA pair |
| Publishing Mac CUDA / x86_64 | the Mac remains non-CUDA; CUDA evidence now comes from the Colab T4 smokes and the local Windows RTX 5060 runs |

## Earlier host search — 23 December 2026

These candidates were inspected before the Colab T4 allocation. None of them cleared a mandatory gate on their own.

| Candidate | What was observed | Why it did not clear the gate |
| --- | --- | --- |
| This Mac | arm64, no `nvidia-smi`, `torch.cuda.is_available()` false | No NVIDIA device |
| Docker Desktop | `linux/arm64`, 8 GB RAM allocated | Emulated x86_64 is not a genuine x86_64 host |
| Existing Oracle VM | `aarch64`, ARM Neoverse-N1, 2 CPUs, 11 GB RAM, no NVIDIA device | ARM Linux is not x86_64 and has no CUDA GPU |
| Kaggle | Login required in the earlier pass | No GPU runtime was allocated there |
| GitHub-hosted `ubuntu-latest` | Public-repo runners are genuine x86_64 Linux | Current P2 code is unpublished, and the Colab VM already provided x86_64 |

Rosetta, Docker `linux/amd64`, Apple CPU mode, and the Oracle ARM VM are still not recorded as x86_64 or CUDA evidence.

## Approval boundary

Paid cloud GPU rental, hardware purchase, and driver changes were not performed. The Colab T4 session used an already signed-in free notebook runtime. The RTX 5060 runs used a locally owned laptop; the only install change was the cu128 torch wheel source pinned in `pyproject.toml`. The pinned snapshots were downloaded explicitly through `prepare-models`. No result in this repository was fabricated from a skip, mock, or unit test.
