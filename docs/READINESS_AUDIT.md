# P2.1 readiness audit

Recorded 23 December 2026 before and after the measurement-hardening changes. This page is the host and repository audit for Priority 2. It does not claim non-Apple hardware validation.

## Repository identity

| Item | Observed |
| --- | --- |
| Workspace | `/Users/ante/Developer/AI-Engineering/06-PROJECTS/08-llm-inference-benchmark` |
| Public remote | `https://github.com/ai-xps/llm-inference-benchmark` |
| Branch | `main` tracking `origin/main` |
| Commit at audit start | `49e71f7cf9bdc840e64900828e952a888aa7d6a7` |
| Working tree at audit start | clean |

## Immutable Apple baseline

These raw files were not rewritten.

| File | SHA-256 |
| --- | --- |
| `results/raw/smoke-apple/20261222T232818Z_093bf45337f7.jsonl` | `bcbf4a886ee6829ab65a84e888a4093c8a3ad98ca21232e7b43c7cf8c66ec6a0` |
| `results/raw/quantisation-apple/20261223T002220Z_5a10f565a09d.jsonl` | `cb10a097400e63d669b499488b0aa0a05d505f8b36ee4a855f50add248ac4d07` |
| `results/raw/context-length-apple/20261223T002338Z_020f8260f481.jsonl` | `52a2ff0018fbc319414109169085d06ede51e39b91fb150d433db8498b92718a` |

Host for that baseline: Apple M5 Max, 128 GB unified memory, macOS 27.3, arm64, MLX 0.33.0, MLX-LM 0.32.2.

## Host access matrix

Inspected on this Mac during the P2 session.

| Track | Access on this host | Evidence command | Result |
| --- | --- | --- | --- |
| Apple MLX | yes | `uv run inference-bench doctor --backend mlx` | exit 0 |
| NVIDIA CUDA | no | `uv run inference-bench doctor --backend transformers` | exit 2, `torch.cuda.is_available() is false` |
| x86_64 CPU | no, architecture is arm64 | `bash scripts/run_cpu_x86.sh` | exit 2, refused arm64 |
| AMD ROCm | no | `uv run inference-bench doctor --backend rocm` | exit 2, `torch.version.hip` missing |
| vLLM | no | `uv run inference-bench doctor --backend vllm` | exit 2, vLLM not installed |

Also observed:

- `nvidia-smi` not on PATH
- `rocm-smi` not on PATH
- PyTorch 2.14.0, Transformers 5.25.1
- bitsandbytes not installed
- `torch.version.cuda` is `None`
- `torch.version.hip` is `None`
- CPU doctor exits 0 because Transformers can run on CPU, and the reason now states that arm64 is not x86_64 evidence

Paid cloud GPU rental was not authorised and was not used.

## Baseline checks before code changes

| Check | Outcome |
| --- | --- |
| `uv run python -m pytest -q` | 36 passed, 4 skipped |
| `uv run ruff check .` | clean |

## Ranked engineering concerns found in the existing code

1. Transformers generation used `TextIteratorStreamer` and treated text chunks as token events. Chunk boundaries are not token boundaries, so client decode throughput was not token-accurate.
2. CUDA peak memory was reset after model load, not before each measured request.
3. CUDA 4-bit and 8-bit loads used `load_in_4bit` / `load_in_8bit` flags without recording `BitsAndBytesConfig` fields such as NF4 versus FP4 and double quantisation.
4. `scripts/run_cuda.sh` only ran the CUDA doctor. It did not execute a benchmark.
5. ROCm could be confused with CUDA because PyTorch exposes HIP through `torch.cuda`.
6. Comparison eligibility did not separate controlled unquantised cross-runtime BF16 from indicative native quantisation.
7. Run records lacked Git commit, dirty-tree flag, config hash, and prompt token-id hash.
8. The vLLM adapter still refuses to start a server. That remains an optional serving experiment, not a completed path.

## What this audit does not do

- It does not invent CUDA, ROCm, x86_64, vLLM, or llama.cpp results.
- It does not treat unit tests, mocks, or skipped integration tests as hardware evidence.
- It does not substitute Apple CPU mode for an x86_64 CPU baseline.
