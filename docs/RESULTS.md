# Recorded results

These numbers come from append-only JSONL. Historical Apple 10-run files from 22–23 December 2026 stay unchanged. The 25 December 2026 Apple completion runs use new experiment IDs and 30 measured repetitions. Warm-up records are stored and excluded from the medians below. Full generated output: [../reports/benchmark_report.md](../reports/benchmark_report.md).

Apple host: Apple M5 Max, 128 GB unified memory, macOS 27.3, arm64, MLX 0.33.0, MLX-LM 0.32.2. CUDA was unavailable on that host. Neural Accelerator activation was not verified. The Colab T4 and RTX 5060 sections below declare their own hosts.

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

## Apple completion — 30 measured runs

Recorded 25 December 2026 on the same Apple M5 Max, MLX 0.33.0, MLX-LM 0.32.2. Two warm-ups and 30 measured runs per cell. Historical 10-run JSONL was not rewritten. A 30-run p95 remains exploratory; the protocol asks for at least 100 observations before treating p95 as a tail-latency estimate.

Quantisation completion used commit `afdf695` with a clean tree. Context-length completion used the same commit with a dirty tree because the unpublished quantisation-completion artefacts were already present.

### Experiment A completion — quantisation

Config: `benchmarks/quantisation-apple-completion.yaml`. Prompt `ctx-2048`, actual input 2047 tokens. 96/96 records succeeded.

| Quantisation | n | Median TTFT (ms) | Median client decode (tok/s) | Median runtime decode (tok/s) | Median end-to-end (ms) | Median MLX peak memory |
| --- | --- | --- | --- | --- | --- | --- |
| BF16 | 30 | 562.48 | 32.61 | 33.09 | 2657.58 | 17.57 GB |
| 8-bit affine | 30 | 590.64 | 60.02 | 60.90 | 1727.63 | 9.70 GB |
| 4-bit affine | 30 | 556.91 | 102.34 | 103.76 | 1260.39 | 5.61 GB |

On this host and workload, 4-bit again gave the highest decode throughput and the lowest MLX peak memory. Unlike the historical 10-run matrix, 8-bit did not have the lowest median TTFT in this 30-run matrix. TTFT is not a pure prefill timer.

Raw file: `results/raw/quantisation-apple-completion/20261225T201419Z_4667066c8c86.jsonl`

### Experiment B completion — context length

Config: `benchmarks/context-length-apple-completion.yaml`. Qwen3-8B MLX 4-bit. 96/96 records succeeded.

| Requested input tokens | Actual input tokens | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median MLX peak memory |
| --- | --- | --- | --- | --- | --- | --- |
| 128 | 127 | 30 | 55.20 | 109.50 | 650.35 | 5.10 GB |
| 2048 | 2047 | 30 | 550.37 | 101.57 | 1259.59 | 5.61 GB |
| 8192 | 8191 | 30 | 2751.38 | 85.76 | 3580.27 | 6.47 GB |

Longer prompts still increased TTFT sharply on this host. Decode throughput still declined as context grew. The 4-bit 2048-token cells in the two completion experiments are close and remain separate experiments.

Raw file: `results/raw/context-length-apple-completion/20261225T201744Z_49321758ac83.jsonl`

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

## RTX 5060 Laptop GPU runs — 31 December 2026

These runs were executed locally on 31 December 2026: NVIDIA GeForce RTX 5060 Laptop GPU, 8,546,484,224 bytes VRAM (7.96 GiB as reported by PyTorch), driver 610.74, CUDA runtime 12.8, torch 2.11.0+cu128 (Blackwell sm_120), transformers 5.25.1, bitsandbytes 0.51.0, Windows 11, Intel CPU with 20 logical cores, 16 GB system RAM. This is a consumer laptop GPU, not a data-centre card. These numbers are not comparable to the Apple MLX tables or the Colab T4 smokes.

### RTX 5060 smokes

Two warm-ups and two measured runs for the 1.5B smoke; one warm-up and two measured runs for the 8B probes. Two-run medians are exploratory.

| Group | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median CUDA peak memory |
| --- | --- | --- | --- | --- | --- |
| smoke-cuda / Qwen2.5-1.5B BF16 | 2 | 72.13 | 18.40 | 1759.44 | 2.90 GB |
| smoke-cuda-8b-nf4 / bitsandbytes NF4 double quant | 2 | 642.75 | 1.80 | 17853.88 | 5.71 GB |
| smoke-cuda-8b-int8 / bitsandbytes 8-bit | 2 | 3041.15 | 0.63 | 52111.37 | 8.96 GB |

These smokes reuse the Colab experiment IDs, so the generated report groups T4 and RTX 5060 smoke records together. Per-host numbers come from the separate raw files:

- `results/raw/smoke-cuda/20261231T111015Z_5a84c1e51323.jsonl`
- `results/raw/smoke-cuda-8b-nf4/20261231T120603Z_4bdd637af0cd.jsonl`
- `results/raw/smoke-cuda-8b-int8/20261231T120856Z_3d49289b135a.jsonl`

### Qwen3-8B BF16 — did not load

Both BF16 load attempts failed with CUDA OOM during weight load: the `configs/cuda-8b-bf16-probe.yaml` probe and the BF16 arm of the frozen `benchmarks/cuda_quantisation.yaml`, whose runner aborts the whole experiment on a model-load failure. No BF16 8B JSONL exists for this host. Details and exact error text: [../reports/cuda_8b_bf16_oom_rtx5060.txt](../reports/cuda_8b_bf16_oom_rtx5060.txt).

### Quantisation on 8 GB — INT8 and NF4, 30 measured runs

Because the frozen three-arm matrix aborts on the BF16 load failure, the INT8 and NF4 arms were re-run unchanged as `benchmarks/cuda_quantisation_8gb.yaml` (experiment ID `quantisation-cuda-8gb`), with the BF16 arm documented as an OOM instead of invented. Prompt `ctx-2048`, actual input 2047 tokens, output stopped at EOS at 68–73 tokens. Two warm-ups and 30 measured runs per arm. 64/64 records succeeded.

| Quantisation | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median CUDA peak memory | Median load time (s) |
| --- | --- | --- | --- | --- | --- | --- |
| NF4 double quant, BF16 compute | 30 | 2788.97 | 12.24 | 8659.87 | 7.30 GB | 29.7 |
| INT8 (llm_int8_threshold 6.0) | 30 | 165375.55 | 0.34 | 365695.86 | 10.43 GB | 104.9 |

`accelerator_memory_free_bytes` was 0 in every record of this experiment: both arms filled the card. The INT8 arm's median CUDA peak of 10.43 GB exceeds the 7.96 GiB device capacity without an OOM, which is consistent with the Windows driver spilling CUDA allocations into shared system memory; that spill is the most plausible explanation for the roughly 165-second TTFT and 0.34 tok/s decode, but the spill mechanism itself was not instrumented. On this 8 GB card the INT8 arm completed and is published, and it is not a usable configuration in practice. bitsandbytes again warned that INT8 matmul cast BF16 inputs to float16.

Raw file: `results/raw/quantisation-cuda-8gb/20261231T131627Z_ce6386d86862.jsonl`

### Context length on 8 GB — NF4, 30 measured runs, 8192 failed

The frozen `benchmarks/cuda_context_length.yaml` (Qwen3-8B NF4, 128-token output cap) executed in full. 64 of 96 records succeeded; every `ctx-8192` record — 2 warm-ups and 30 measured — failed with `OutOfMemoryError` ("Tried to allocate 8.00 GiB. GPU 0 has a total capacity of 7.96 GiB"). The failures are preserved in the JSONL.

| Requested input tokens | Actual input tokens | n | Median TTFT (ms) | Median client decode (tok/s) | Median end-to-end (ms) | Median CUDA peak memory |
| --- | --- | --- | --- | --- | --- | --- |
| 128 | 127 | 30 | 676.01 | 1.78 | 49610.47 | 5.72 GB |
| 2048 | 2047 | 30 | 2833.23 | 1.84 | 41893.81 | 7.30 GB |
| 8192 | — | 0 of 30 | — | — | — | OOM on every attempt |

The NF4 `ctx-2048` cell appears in both RTX 5060 experiments with very different decode medians: 1.84 tok/s in this context-length run against 12.24 tok/s in the quantisation matrix, on the same host, model artefact, and prompt. The cause was not isolated — the runs happened at different times with different preceding GPU activity — so both results are published separately and are not averaged. This gap is itself evidence that single-experiment numbers on a memory-saturated 8 GB card are fragile.

Raw file: `results/raw/context-length-cuda/20261231T121831Z_9a09210002cd.jsonl`

## What was not run

- Experiment C, Qwen3-14B scaling, was optional and was not executed
- Qwen3-8B BF16 CUDA generation: it OOMed during load on the 15 GB Colab T4 and on the 8 GB RTX 5060
- The BF16 arm of the frozen 30-run `benchmarks/cuda_quantisation.yaml`; its INT8 and NF4 arms ran as `benchmarks/cuda_quantisation_8gb.yaml` on the RTX 5060
- The `ctx-8192` cell of `benchmarks/cuda_context_length.yaml` produced only OOM failures on the RTX 5060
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
