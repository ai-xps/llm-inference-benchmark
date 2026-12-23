# Limitations

This benchmark measures local inference systems. The published numbers support only the claims below.

## Platform limits

- The publishing host has no CUDA, ROCm, or vLLM runtime. Those backends are implemented and tested with skips or mocks. They are not hardware-validated here.
- Apple Silicon uses unified memory. MLX allocator counters and process RSS are not dedicated VRAM.
- A CPU Transformers path exists and is labelled CPU. It was not used as a substitute GPU result.

## Measurement limits

- Time to first token includes runtime overhead beyond prompt processing. Prefill throughput is stored only when the runtime reports it.
- Missing metrics are `null`. They are not filled with zero.
- Tokenisation happens before the request clock starts.
- Qwen3 thinking is disabled so output length stays a systems variable rather than a reasoning-length variable.
- Actual prompt lengths may differ from the request by one token. The builder fails if it cannot land inside that tolerance.

## Experimental limits

- Core experiments use two warm-ups and ten measured runs. That sample is exploratory.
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
