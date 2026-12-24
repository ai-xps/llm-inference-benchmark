# Limitations

This benchmark measures local inference systems. The published numbers support only the claims below.

## Platform limits

- The publishing Mac has no CUDA, ROCm, or vLLM runtime. CUDA and x86_64 CPU smoke evidence was collected later on a Colab Tesla T4 VM and copied back here.
- That Colab host is a shared 2-vCPU VM with a 15 GB T4. It is genuine NVIDIA and genuine x86_64 hardware, and it is not a dedicated workstation.
- Qwen3-8B BF16 did not fit on the T4. Low-bit 8B smokes did run. The 30-run core matrix remains unexecuted.
- Apple Silicon uses unified memory. MLX allocator counters and process RSS are not dedicated VRAM.
- Cross-platform completion remains incomplete until a host can run the frozen 30-run CUDA core matrix, including 8B BF16.

## Measurement limits

- Time to first token includes runtime overhead beyond prompt processing. Prefill throughput is stored only when the runtime reports it.
- Missing metrics are `null`. They are not filled with zero.
- Tokenisation happens before the request clock starts.
- Qwen3 thinking is disabled so output length stays a systems variable rather than a reasoning-length variable.
- Actual prompt lengths may differ from the request by one token. The builder fails if it cannot land inside that tolerance.

## Experimental limits

- Published Apple core experiments use two warm-ups and ten measured runs. That sample is exploratory.
- The frozen completion protocol uses at least 30 measured runs per core cell. Those completion configs were not executed. The Colab CUDA and CPU runs are smokes.
- Temperature 0 does not freeze scheduling, caches, thermals, or background load.
- Smoke uses a smaller model, a shorter output cap, and two measured runs. It is a pipeline check.
- Experiment C, 14B scaling, was optional and was not run for this publication.
- Output often stopped at EOS before the 128-token cap. Throughput still uses the tokens actually generated.

## Comparison limits

- MLX 4-bit and bitsandbytes 4-bit are different implementations.
- Cross-runtime 4-bit results are indicative, not direct.
- Memory charts stay split by platform.
- Recommendations cite run IDs and apply only to the measured host, runtime, and workload.

## Product limits

- This is not a hosted API, not a production serving benchmark, and not a model-quality evaluation.
- It is not a healthcare system and not a clinical tool.
- Model weights are downloaded by the operator and keep their own licences.
