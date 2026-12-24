# Recorded results

These numbers come from append-only JSONL written on 22–23 December 2026. Warm-up records are stored and excluded from the medians below. Full generated output: [../reports/benchmark_report.md](../reports/benchmark_report.md).

Host: Apple M5 Max, 128 GB unified memory, macOS 27.3, arm64, MLX 0.33.0, MLX-LM 0.32.2. CUDA was unavailable. Neural Accelerator activation was not verified.

Prompt lengths landed one token under the requested targets and stayed inside the one-token tolerance: 127/128, 2047/2048, and 8191/8192.

## Smoke check

Model: `Qwen/Qwen2.5-1.5B-Instruct` revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, local MLX 4-bit conversion. Two warm-ups and two measured runs, 128 requested input tokens, 32 output tokens.

| Group | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median MLX peak memory |
| --- | --- | --- | --- | --- | --- |
| smoke-apple / 4-bit / smoke-128 | 2 | 17.05 | 369.42 | 100.98 | 1.25 GB |

This smoke checks the measurement pipeline. It is not a core 8B result and is excluded from core recommendations.

Raw file: `results/raw/smoke-apple/20261222T232818Z_093bf45337f7.jsonl`

## Experiment A — quantisation

Model: `Qwen/Qwen3-8B` revision `b968826d9c46dd6066d109eabc6255188de91218`. BF16, affine 8-bit group 64, and affine 4-bit group 64 were converted locally from that revision. Prompt `ctx-2048`. Two warm-ups and ten measured runs per variant. Qwen3 thinking was off. Temperature 0. Output stopped at EOS, typically 69–73 tokens, below the 128-token cap.

| Quantisation | n | Median TTFT (ms) | Median client decode (tok/s) | Median runtime decode (tok/s) | Median end-to-end (ms) | Median MLX peak memory |
| --- | --- | --- | --- | --- | --- | --- |
| BF16 | 10 | 577.45 | 32.62 | 33.10 | 2659.37 | 17.57 GB |
| 8-bit affine | 10 | 561.63 | 59.49 | 60.37 | 1703.55 | 9.70 GB |
| 4-bit affine | 10 | 625.32 | 100.65 | 102.05 | 1341.07 | 5.61 GB |

On this host and workload, 4-bit gave the highest decode throughput and the lowest MLX peak memory. 8-bit had the lowest median TTFT in this matrix. TTFT is not a pure prefill timer.

Raw file: `results/raw/quantisation-apple/20261223T002220Z_5a10f565a09d.jsonl`

## Experiment B — context length

Model: Qwen3-8B MLX 4-bit from the same source revision. Two warm-ups and ten measured runs at each requested length.

| Requested input tokens | Actual input tokens | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median MLX peak memory |
| --- | --- | --- | --- | --- | --- | --- |
| 128 | 127 | 10 | 55.18 | 108.30 | 656.01 | 5.10 GB |
| 2048 | 2047 | 10 | 636.37 | 100.49 | 1360.55 | 5.61 GB |
| 8192 | 8191 | 10 | 3033.05 | 85.26 | 3866.53 | 6.47 GB |

Longer prompts increased TTFT sharply on this host. Decode throughput declined as context grew.

Raw file: `results/raw/context-length-apple/20261223T002338Z_020f8260f481.jsonl`

## Colab Tesla T4 and x86_64 CPU smokes

These runs were executed on 23 December 2026 on a Colab VM: Tesla T4, driver 580.82.07, CUDA 13.0, 15,636,086,208 bytes VRAM, Linux x86_64, Intel Xeon CPU @ 2.00GHz, 2 vCPUs. They are smoke checks, not the 30-run core protocol. Apple MLX numbers above are not a direct comparison.

Model for the 1.5B smokes: `Qwen/Qwen2.5-1.5B-Instruct` revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, unquantised BF16. Two warm-ups and two measured runs, 128 requested input tokens, 32 output tokens.

| Group | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median peak memory |
| --- | --- | --- | --- | --- | --- |
| smoke-cuda / BF16 / Tesla T4 | 2 | 135.12 | 18.11 | 1865.08 | 3.11 GB CUDA peak |
| smoke-cpu / BF16 / x86_64 CPU | 2 | 14356.30 | 2.17 | 28611.72 | 4.00 GB process RSS |

The CPU JSONL records `runtime_versions.device=cpu`. CUDA peak memory is `null` on that path. The T4 was present on the VM and was not used by the CPU backend.

Raw files:

- `results/raw/smoke-cuda/20261223T154908Z_23378d362d85.jsonl`
- `results/raw/smoke-cpu/20261223T155108Z_408fbec62996.jsonl`

Qwen3-8B revision `b968826d9c46dd6066d109eabc6255188de91218` on the same T4, one warm-up and two measured runs, 128 requested input tokens, 32 output tokens:

| Group | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median CUDA peak memory |
| --- | --- | --- | --- | --- | --- |
| smoke-cuda-8b-nf4 / bitsandbytes NF4 double quant | 2 | 777.06 | 9.01 | 4218.11 | 6.23 GB |
| smoke-cuda-8b-int8 / bitsandbytes 8-bit | 2 | 331.24 | 4.31 | 7522.32 | 9.62 GB |

Qwen3-8B BF16 did not load. The T4 reported 14.56 GiB capacity and ran out of memory during weight load. That failure is recorded in [../reports/cuda_8b_bf16_oom.txt](../reports/cuda_8b_bf16_oom.txt). No BF16 8B JSONL exists.

Raw files:

- `results/raw/smoke-cuda-8b-nf4/20261223T160059Z_2191aca90e62.jsonl`
- `results/raw/smoke-cuda-8b-int8/20261223T160311Z_22b610bfc2ed.jsonl`

On this T4 smoke, NF4 decode was faster than INT8. bitsandbytes warned that INT8 matmul cast BF16 inputs to float16. These two-run medians are exploratory.

## What was not run

- Experiment C, Qwen3-14B scaling, was optional and was not executed
- Qwen3-8B BF16 CUDA generation, because the T4 OOMed during load
- The frozen 30-run CUDA and Apple completion configs
- No ROCm generation run
- No vLLM serving run
- No Apple CPU run labelled as x86_64

P2 session blockers and command output: [BLOCKERS.md](BLOCKERS.md).

## Null metrics on this Apple host

- `accelerator_memory_total_bytes` and `accelerator_memory_free_bytes` are `null` because Apple Silicon reports unified memory, not dedicated VRAM
- Error fields are `null` on successful runs
- `quant_group_size` is `null` for the BF16 artefact, which is unquantised

## How to read these tables

A same-backend comparison is direct only when host, backend, revision, tokenizer, prompt hash, generation settings, output target, workload, and metric definition match. The 4-bit 2048-token cells in experiments A and B are close, and they remain separate experiments. p95 from ten runs is exploratory. See [metrics.md](metrics.md) and [limitations.md](limitations.md).
