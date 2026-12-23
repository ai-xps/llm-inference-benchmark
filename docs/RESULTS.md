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

## What was not run

- Experiment C, Qwen3-14B scaling, was optional and was not executed
- No NVIDIA CUDA generation run
- No ROCm generation run
- No vLLM serving run
- No CPU generation smoke as part of the Apple working gate

## Null metrics on this Apple host

- `accelerator_memory_total_bytes` and `accelerator_memory_free_bytes` are `null` because Apple Silicon reports unified memory, not dedicated VRAM
- Error fields are `null` on successful runs
- `quant_group_size` is `null` for the BF16 artefact, which is unquantised

## How to read these tables

A comparison is direct only when revision, tokenizer, prompt hash, generation settings, output target, workload, and metric definition match. The 4-bit 2048-token cells in experiments A and B are close, and they remain separate experiments. p95 from ten runs is exploratory. See [metrics.md](metrics.md) and [limitations.md](limitations.md).
