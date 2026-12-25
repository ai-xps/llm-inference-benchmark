# Implementation status

Updated 25 December 2026 after the frozen Apple 30-run completion configs executed on the M5 Max. NVIDIA and x86_64 evidence remains the 23 December Colab VM copy.

| Track | Code | Hardware evidence | Status |
| --- | --- | --- | --- |
| Apple MLX | implemented | M5 Max smoke, historical 10-run JSONL, and 25 December 30-run completion JSONL | measured; historical 10-run files preserved |
| NVIDIA CUDA | Transformers adapter hardened; CUDA configs and handoff scripts added | Colab Tesla T4 smoke for 1.5B BF16, 8B NF4, and 8B INT8; 8B BF16 OOM | smoke executed; 30-run core matrix pending |
| x86_64 CPU | CPU adapter labelled; `scripts/run_cpu_x86.sh` refuses non-x86_64 hosts | Colab x86_64 Xeon CPU smoke, device `cpu` | smoke executed |
| AMD ROCm | labelled `rocm` backend; HIP is not reported as NVIDIA CUDA | no AMD device, HIP missing | blocked, optional |
| vLLM | placeholder remains; server is not started automatically | vLLM not installed | blocked, optional |
| llama.cpp | not added | no same-GGUF Metal and CUDA pair | blocked, stretch |

## Measurement contract after P2.3

- Transformers streaming now consumes token ids from the generation streamer.
- Client decode throughput is computed only from token events. Chunk-only streams leave `decode_tps_client` null.
- Generation-thread exceptions are re-raised on the caller thread. Stalled streams time out.
- CUDA and MLX peak counters are reset before each request.
- CUDA 4-bit loads require explicit `quant_type` and `double_quant`. Default library FP4 is not silently accepted.
- MLX affine and bitsandbytes NF4/FP4 remain different implementations.

## Frozen configs

Historical Apple 10-run configs stay in place:

- `configs/quick.yaml`
- `benchmarks/quantisation.yaml`
- `benchmarks/context_length.yaml`

Executed on the Colab T4 / x86_64 VM:

- `configs/cuda-quick.yaml`
- `configs/cpu-quick.yaml`
- `configs/cuda-8b-bf16-probe.yaml` — load OOM, no JSONL
- `configs/cuda-8b-nf4-probe.yaml`
- `configs/cuda-8b-int8-probe.yaml`

Executed on 25 December 2026 on the Apple M5 Max:

- `benchmarks/quantisation-apple-completion.yaml` — 96/96 records, 30 measured runs per cell
- `benchmarks/context-length-apple-completion.yaml` — 96/96 records, 30 measured runs per cell

Still not executed:

- `benchmarks/cuda_quantisation.yaml` — 30 measured runs; includes 8B BF16, which OOMs on this T4
- `benchmarks/cuda_context_length.yaml` — 30 measured runs

The existing ten-run Apple JSONL remains historical. Cross-platform completion is still unclaimed.

## Local constellation Day 1 — 25 December 2026

LM Studio and Ollama inventory ran on the M5 Max. 12 LM Studio records and 11 Ollama records were installed; none were loaded at inventory time. A bounded smoke of four already installed small models succeeded after one LM Studio retry. No model was downloaded. No constellation role is approved. Details: [DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md](DAY1_LOCAL_INVENTORY_AND_SHORTLIST.md).

## Local constellation Days 2–4 — 25 December 2026

Six approved models were downloaded. Specialist screening, a 100-scenario contract smoke, 30 synthetic model-backed prompts, five sequential orchestration traces, a concurrency-2 probe, and an indicative Nomic runtime comparison ran on the same host. Empty-content failures at a 128-token budget are preserved beside 512-token retries. No role is approved. No soak or savings claim is made. Details: [DAY2_DAY4_CONSTELLATION_EVIDENCE.md](DAY2_DAY4_CONSTELLATION_EVIDENCE.md).
