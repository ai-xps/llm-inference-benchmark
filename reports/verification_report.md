# Verification report

Recorded 23 December 2026 on the publishing host. This page lists commands that were actually executed. It does not invent missing platform results.

Public repository: [https://github.com/ai-xps/llm-inference-benchmark](https://github.com/ai-xps/llm-inference-benchmark)

## Host

| Item | Observed |
| --- | --- |
| Chip | Apple M5 Max |
| CPU cores | 18 |
| Memory | 128 GB unified memory |
| OS | macOS 27.3, Darwin, arm64 |
| Python | 3.12.13 |
| uv | 0.11.21 |
| MLX / MLX-LM | 0.33.0 / 0.32.2 |
| Metal | available |
| PyTorch | 2.14.0, `cuda_available=false` |
| Transformers | 5.25.1 |
| CUDA device | none |
| ROCm | unavailable |
| vLLM | not installed |
| Neural Accelerator activation | not verified |
| Host id | `90493b64acceff134a7376324be9355fe06b11368d8efbb996cf7bca5981b6d2` |

Serial numbers were not stored. Environment snapshots record `python_executable` as `python3`.

## Working gate

| Check | Command | Outcome |
| --- | --- | --- |
| Unit and integration tests | `uv run pytest` | 36 passed, 4 skipped |
| Lint | `uv run ruff check .` | All checks passed |
| CLI help | `uv run inference-bench --help` | Exit 0 |
| Apple doctor | `uv run inference-bench doctor --backend mlx` | Exit 0 |
| CUDA doctor | `uv run inference-bench doctor --backend transformers` | Exit 2, CUDA unavailable |
| CPU doctor | `uv run inference-bench doctor --backend cpu` | Exit 0 |
| Config validation | `uv run inference-bench validate-config configs/quick.yaml` | `valid: smoke-apple backend=mlx` |
| Smoke run | `uv run inference-bench run --config configs/quick.yaml` | 4 successes, 0 failures, backend `mlx` |
| Experiment A | `uv run inference-bench run --config benchmarks/quantisation.yaml` | 36 successes, 0 failures, backend `mlx` |
| Experiment B | `uv run inference-bench run --config benchmarks/context_length.yaml` | 36 successes, 0 failures, backend `mlx` |
| Report | `uv run inference-bench report` | 76 raw records, 5 figures, Markdown written |

## Integration skips

A skip is not a pass for that platform.

- MLX smoke: executed and passed
- CPU generation: skipped because CPU smoke is labelled separately and is not part of the Apple MLX working gate
- CUDA: skipped because `torch.cuda.is_available()` is false
- ROCm: skipped because ROCm hardware is not available on this host
- vLLM: skipped because vLLM is not installed

## Models prepared on this host

Weights stay out of git.

| Artefact | Local size | Notes |
| --- | --- | --- |
| `models/Qwen2.5-1.5B-Instruct` | 2.9 GB | revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |
| `models/Qwen2.5-1.5B-Instruct-mlx-4bit` | 839 MB | smoke conversion |
| `models/Qwen3-8B` | 16 GB | revision `b968826d9c46dd6066d109eabc6255188de91218` |
| `models/Qwen3-8B-mlx-bf16` | 15 GB | no quantisation config |
| `models/Qwen3-8B-mlx-8bit` | 8.1 GB | affine, 8-bit, group size 64 |
| `models/Qwen3-8B-mlx-4bit` | 4.3 GB | affine, 4-bit, group size 64 |

## Raw evidence

| File | Records | SHA-256 |
| --- | --- | --- |
| `results/raw/smoke-apple/20261222T232818Z_093bf45337f7.jsonl` | 4 | `bcbf4a886ee6829ab65a84e888a4093c8a3ad98ca21232e7b43c7cf8c66ec6a0` |
| `results/raw/quantisation-apple/20261223T002220Z_5a10f565a09d.jsonl` | 36 | `cb10a097400e63d669b499488b0aa0a05d505f8b36ee4a855f50add248ac4d07` |
| `results/raw/context-length-apple/20261223T002338Z_020f8260f481.jsonl` | 36 | `52a2ff0018fbc319414109169085d06ede51e39b91fb150d433db8498b92718a` |

All 76 records succeeded. 14 warm-ups were excluded from summary statistics. 62 measured records entered the report groups, including 2 smoke measured runs.

## Metrics captured on MLX

Present on successful measured runs:

- `ttft_ms`
- `prefill_tps_runtime`
- `decode_tps_client`
- `decode_tps_runtime`
- `e2e_latency_ms`
- `load_time_ms`
- process RSS
- MLX active, cache, and peak memory
- actual input and output token counts
- prompt SHA-256

Null on this Apple host:

- `accelerator_memory_total_bytes`
- `accelerator_memory_free_bytes`
- error fields on successful runs
- `quant_group_size` on the BF16 artefact

Prompt lengths were 127, 2047, and 8191 against requested 128, 2048, and 8192. That is inside the one-token tolerance.

## Pending hardware validation

- NVIDIA CUDA generation on a real NVIDIA host
- AMD ROCm generation on a real AMD host
- vLLM serving on a verified CUDA host
- Experiment C, optional Qwen3-14B scaling, was not run
- CPU generation numbers were not published

## README commands executed here

The install, doctor, validate-config, pytest, Ruff, smoke, core experiment, and report commands in `README.md` were executed on this host, except that `prepare-models` had already completed earlier in the same implementation session and was not repeated after the artefacts existed.

## Limitations

See [../docs/limitations.md](../docs/limitations.md). These measurements describe one Apple M5 Max, one MLX runtime, and the documented workloads.
