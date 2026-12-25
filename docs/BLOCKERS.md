# Blockers

Updated 23 December 2026 after a signed-in Colab T4 session. The Apple M5 Max remains the publishing host. Hardware evidence below was executed on the allocated Colab VM, then copied back into this repository.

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
| Qwen3-8B BF16 on this T4 | failed during load with CUDA OOM; 14.56 GiB device |
| Frozen 30-run CUDA core matrix | not executed; BF16 8B cannot load on this T4 |
| Frozen 30-run Apple completion configs | executed 25 December 2026; historical 10-run JSONL remains unchanged |
| AMD ROCm | still blocked; no AMD host |
| vLLM | still blocked; not installed on the measured hosts |
| llama.cpp | still blocked; no same-GGUF Metal and CUDA pair |
| Publishing Mac CUDA / x86_64 | still unavailable locally; evidence came from Colab |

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

Paid cloud GPU rental, hardware purchase, and driver changes were not performed. The Colab T4 session used an already signed-in free notebook runtime. The pinned 1.5B and 8B snapshots were downloaded onto that runtime so the smoke could run. No result in this repository was fabricated from a skip, mock, or unit test.
