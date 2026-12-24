# P2 verification report

Recorded 23 December 2026. This page lists commands executed during the Priority 2 completion session and the later Colab blocker-clearing pass. It does not invent missing platform results.

## Publishing host

| Item | Observed |
| --- | --- |
| Chip | Apple M5 Max |
| Architecture | arm64 |
| OS | macOS 27.3 |
| Python | 3.12.13 |
| Git commit at session start | `49e71f7cf9bdc840e64900828e952a888aa7d6a7` |
| CUDA | unavailable |
| ROCm | unavailable |
| vLLM | not installed |

## Colab execution host

| Item | Observed |
| --- | --- |
| Runtime | Google Colab T4, Python 3 kernel |
| GPU | Tesla T4, 15360 MiB, driver 580.82.07, CUDA 13.0 |
| Architecture | x86_64 |
| CPU | Intel Xeon CPU @ 2.00GHz, 2 vCPUs |
| Project Python | 3.12.16 via `uv python install 3.12` |
| torch | 2.14.0+cu130 |
| transformers | 5.25.1 |
| bitsandbytes | 0.51.0 |
| HIP | absent |

Hardware probe: [colab_t4_hardware.txt](colab_t4_hardware.txt)

## Executed checks on the publishing Mac

| Check | Command | Outcome |
| --- | --- | --- |
| Unit and integration tests | `uv run python -m pytest -q` | 56 passed, 4 skipped |
| Lint | `uv run ruff check .` | exit 0 |
| CUDA doctor | `uv run inference-bench doctor --backend transformers` | exit 2 |
| CUDA smoke handoff | `bash scripts/run_cuda.sh` | exit 2 |
| x86_64 CPU handoff | `bash scripts/run_cpu_x86.sh` | exit 2, refused arm64 |
| ROCm doctor | `uv run inference-bench doctor --backend rocm` | exit 2 |
| vLLM doctor | `uv run inference-bench doctor --backend vllm` | exit 2 |

## Executed checks on the Colab T4 VM

| Check | Outcome |
| --- | --- |
| `nvidia-smi` | Tesla T4, CUDA 13.0 |
| `doctor --backend transformers` | exit 0, Tesla T4 |
| `doctor --backend cpu` | exit 0, architecture x86_64 |
| `configs/cuda-quick.yaml` | 4 successes, 0 failures |
| `scripts/run_cpu_x86.sh` | 4 successes, 0 failures, device `cpu` |
| Qwen3-8B BF16 probe | exit 1, CUDA OOM during load, no JSONL |
| Qwen3-8B NF4 probe | 3 successes, 0 failures |
| Qwen3-8B INT8 probe | 3 successes, 0 failures |

JSONL checksums:

| File | SHA-256 |
| --- | --- |
| `results/raw/smoke-cuda/20261223T154908Z_23378d362d85.jsonl` | `1d66df9d42a702b40a1655ce1594cff7106826ed9f03655d6a2cf3210c7c102f` |
| `results/raw/smoke-cpu/20261223T155108Z_408fbec62996.jsonl` | `484f55018ab398d6d2dd25a186399a8e9c76e5ee7f4bf8317ed692db1e9eb1dd` |
| `results/raw/smoke-cuda-8b-nf4/20261223T160059Z_2191aca90e62.jsonl` | `cebf5c341b3c8be146f0acfd67b53362a9857148c87be7b836d5c03f3711e1ac` |
| `results/raw/smoke-cuda-8b-int8/20261223T160311Z_22b610bfc2ed.jsonl` | `8d28885922e9bb94cbb06c21500bb85509ccd5995c5b15c29bb6e3a620072f08` |

## Apple baseline checksums after P2 work

| File | SHA-256 |
| --- | --- |
| smoke Apple JSONL | `bcbf4a886ee6829ab65a84e888a4093c8a3ad98ca21232e7b43c7cf8c66ec6a0` |
| quantisation Apple JSONL | `cb10a097400e63d669b499488b0aa0a05d505f8b36ee4a855f50add248ac4d07` |
| context-length Apple JSONL | `52a2ff0018fbc319414109169085d06ede51e39b91fb150d433db8498b92718a` |

## Completion gate

Genuine NVIDIA CUDA smoke and genuine x86_64 CPU smoke now exist. Cross-platform completion is still **not** fully met: the frozen 30-run CUDA core matrix was not executed, and Qwen3-8B BF16 does not fit on this T4. ROCm, vLLM, and llama.cpp remain optional and unexecuted.

See [../docs/BLOCKERS.md](../docs/BLOCKERS.md).
