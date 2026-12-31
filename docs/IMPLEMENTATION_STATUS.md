# Implementation status

Updated 31 December 2026 after local RTX 5060 Laptop GPU (8 GB, Windows 11) CUDA runs. Apple evidence remains the 25 December M5 Max completion; x86_64 CPU evidence remains the 23 December Colab VM copy.

| Track | Code | Hardware evidence | Status |
| --- | --- | --- | --- |
| Apple MLX | implemented | M5 Max smoke, historical 10-run JSONL, and 25 December 30-run completion JSONL | measured; historical 10-run files preserved |
| NVIDIA CUDA | Transformers adapter hardened; CUDA configs, handoff scripts, and a Windows cu128 torch source added | Colab T4 smokes; RTX 5060 smokes, 30-run NF4 context-length matrix (ctx-8192 all OOM), and 30-run INT8+NF4 quantisation matrix; 8B BF16 OOM on both CUDA hosts | 30-run NF4/INT8 cells measured on an 8 GB laptop GPU; BF16 8B arm still unmeasured on CUDA |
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

Executed on 31 December 2026 on the local RTX 5060 Laptop GPU (Windows 11):

- `configs/cuda-quick.yaml`, `configs/cuda-8b-nf4-probe.yaml`, `configs/cuda-8b-int8-probe.yaml` — smokes succeeded
- `configs/cuda-8b-bf16-probe.yaml` — load OOM, no JSONL; see `reports/cuda_8b_bf16_oom_rtx5060.txt`
- `benchmarks/cuda_context_length.yaml` — 64/96 records succeeded; every `ctx-8192` record OOMed and is preserved
- `benchmarks/cuda_quantisation.yaml` — aborted on the BF16 arm's load OOM before any JSONL row
- `benchmarks/cuda_quantisation_8gb.yaml` — the INT8 and NF4 arms of the frozen matrix, unchanged; 64/64 records, 30 measured runs per arm

Still not executed anywhere:

- the BF16 arm of `benchmarks/cuda_quantisation.yaml` — 8B BF16 OOMs on both the 15 GB T4 and the 8 GB RTX 5060

The existing ten-run Apple JSONL remains historical. Cross-platform completion is still unclaimed: the CUDA evidence is an 8 GB laptop GPU that cannot run the BF16 arm or the 8192-token context cell.
