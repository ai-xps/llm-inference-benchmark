# Methodology

## Models

- Smoke: `Qwen/Qwen2.5-1.5B-Instruct` revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- Core: `Qwen/Qwen3-8B` revision `b968826d9c46dd6066d109eabc6255188de91218`
- Optional scaling: `Qwen/Qwen3-14B` revision `40c069824f4251a91eefaf281ebe4c544efd3e18`

Core BF16, 8-bit and 4-bit MLX artefacts are converted locally from the same source revision. Unrelated community checkpoints are not treated as identical. Cached mixture-of-experts checkpoints are not used as substitutes.

Download uses `huggingface_hub.snapshot_download(..., revision=<sha>)`. Conversion uses the MLX-LM Python API so the source revision stays pinned.

## Prompts

Each prompt uses:

- system: `You are a helpful assistant.`
- user prefix: `Summarise the following technical notes.`
- a repeated public-domain compiler paragraph

The chat template is applied before token counting. Qwen3 thinking is disabled with `enable_thinking=False`. The builder must hit the requested length within one token or the run fails. The rendered prompt SHA-256, requested length, and actual length are stored.

## Run policy

- Seed 0
- Temperature 0
- Concurrency 1
- Two warm-ups
- Ten measured runs for the published Apple core experiments
- At least 30 measured runs for the frozen completion protocol
- Two measured runs for the smoke check
- Up to 128 new tokens
- Tokenisation happens before the request clock starts

Warm-ups are persisted and excluded from summary statistics.

## Experiment matrix

| Experiment | Config | Model | Purpose |
| --- | --- | --- | --- |
| Smoke | `configs/quick.yaml` | 1.5B MLX 4-bit | Prove the measurement path |
| A Quantisation | `benchmarks/quantisation.yaml` | 8B BF16 / 8-bit / 4-bit | Compare local MLX quantisation at 2048 tokens |
| B Context length | `benchmarks/context_length.yaml` | 8B 4-bit | Compare 128 / 2048 / 8192 requested tokens |
| C Scaling | `benchmarks/model_scaling.yaml` | 8B and 14B 4-bit | Optional, after A and B succeed |
| CUDA smoke | `configs/cuda-quick.yaml` | 1.5B HF BF16 | NVIDIA handoff smoke; not run on this Mac |
| A completion | `benchmarks/quantisation-apple-completion.yaml` | 8B BF16 / 8-bit / 4-bit | 30 measured Apple runs; historical 10-run JSONL stays separate |
| B completion | `benchmarks/context-length-apple-completion.yaml` | 8B 4-bit | 30 measured Apple runs at 128 / 2048 / 8192 |
| CUDA A | `benchmarks/cuda_quantisation.yaml` | 8B BF16 / bitsandbytes 8-bit / NF4 | 30 measured runs on a real NVIDIA host |
| CUDA B | `benchmarks/cuda_context_length.yaml` | 8B bitsandbytes NF4 | 128 / 2048 / 8192 on a real NVIDIA host |
| x86_64 CPU smoke | `configs/cpu-quick.yaml` | 1.5B HF BF16 | x86_64 only; refused on arm64 |

## Comparison rules

A comparison is same-backend direct only when host, backend, revision, tokenizer, prompt hash, generation settings, output target, workload and metric definition match. Unquantised BF16 across runtimes is a controlled cross-runtime comparison. Cross-runtime 4-bit results are indicative because MLX affine and bitsandbytes NF4/FP4 are different implementations. Memory charts stay split by platform.

## Statistics

Successful measured runs only. Percentiles use NumPy `method="linear"`. If `n < 2`, sample standard deviation is null. With ten runs, p95 is exploratory.

## Host controls

The runner records process RSS, available system memory, CPU percent, and macOS memory pressure when readable. It does not invent GPU utilisation on Apple. Load time is stored separately from warm request metrics.
