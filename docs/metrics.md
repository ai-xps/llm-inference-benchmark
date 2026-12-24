# Metrics

All durations use `time.perf_counter_ns` and are stored in milliseconds.

| Metric | Definition | Provenance |
| --- | --- | --- |
| TTFT | Request start to first client-observed generated token | client-observed |
| Prefill throughput | Runtime prompt tokens per second when the backend exposes prompt token count and prompt rate | runtime-reported or null |
| Decode throughput, client | `(output_tokens - 1) / (t_last - t_first)` when at least two output tokens exist | client-observed |
| Decode throughput, runtime | Backend-reported generation tokens per second | runtime-reported or null |
| End-to-end latency | Request start through the final stream event | client-observed |
| Load time | Model load start to usable model state | client-observed, excluded from warm stats |
| Process RSS | Resident host memory of the benchmark process | process |
| Backend memory | MLX allocator counters or CUDA allocated/reserved/peak counters | backend-native |

Missing values are JSON `null`, never zero.

Prefill is never derived from TTFT. TTFT includes runtime overhead beyond prompt processing.

On Apple Silicon, `mx.get_peak_memory()` is not OS footprint. Active, cache and peak allocator values are recorded separately. None of these counters is dedicated VRAM.

CUDA work is synchronised before and after timed device operations. CUDA and MLX peak counters are reset before each request so the recorded peak is per request, not an accumulation from model load.

Transformers client decode uses token-id events. A text chunk is not treated as a token. If only chunks are observed, client decode throughput is null.
