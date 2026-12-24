# FAQ

## Can one benchmark compare Apple and NVIDIA?

Yes, for aligned workloads and explicit metric definitions. The report keeps platform and runtime context and marks quantisation differences as indicative.

## Is Apple unified memory the same as NVIDIA VRAM?

No. Apple Silicon shares physical memory between CPU and GPU. NVIDIA GPUs have dedicated VRAM. The counters are reported separately.

## Can MLX 4-bit and bitsandbytes 4-bit be treated as identical?

No. Formats, grouping, kernels and conversion paths differ. Record the implementation and qualify the comparison.

## Does TTFT measure prefill time?

Not necessarily. TTFT includes request and runtime overhead. Prefill is reported separately only when the runtime exposes a defensible boundary.

## Why synchronise CUDA?

GPU work is asynchronous. Unsynchronised host clocks can under-report device time.

## Why is vLLM separate?

vLLM is a serving system with batching and scheduling. Its throughput is not the same workload as single-request Transformers generation.

## What if no NVIDIA host is available?

The CUDA backend is unit-tested with mocks. NVIDIA hardware validation stays blocked until a real NVIDIA run. CPU fallback is labelled CPU. Apple arm64 CPU mode is not an x86_64 baseline.

## What if an 8-bit or 4-bit model is unavailable?

Convert from the pinned source revision, or mark that cell unavailable. Do not substitute an unrelated checkpoint without recording the change.

## How should p95 be read with ten runs?

As a small-sample exploratory statistic, not a stable production percentile.

## Are results deterministic?

Temperature zero improves repeatability. Scheduling, caches, thermals and system load still vary. Conditions and repetitions are recorded.

## What is the first useful deliverable?

One real Apple Silicon run, a tested CUDA backend design, and hardware-independent tests. The project is not fully cross-platform validated until a real non-Apple host is tested.

## Why is Qwen3 thinking disabled?

Thinking mode can emit long hidden reasoning tokens and change output length. The benchmark measures inference systems, not reasoning quality, so thinking is switched off.

## Why convert locally from one revision?

Using independently published community checkpoints would mix conversion tools and revisions. Local conversion from one pinned source keeps the quantisation matrix comparable within a runtime.
