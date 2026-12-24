# Project aim, objectives, and success criteria

## Aim

Build a reproducible local benchmark that measures real open-weight language-model inference on Apple Silicon and labelled non-Apple hardware, keeps every raw observation, and refuses to invent results.

The project answers a systems question: under a documented workload, how long does a model take to produce the first token, how quickly does it decode, how much memory does the backend report, and which of those numbers can actually be compared.

## Objectives

1. Provide one shared typed engine for configuration, running, persistence, statistics, and reporting.
2. Implement a first-class Apple Silicon track using MLX-LM, validated on real Apple hardware.
3. Implement a first-class non-Apple track using Hugging Face Transformers, with CUDA used only when `torch.cuda.is_available()` and a real device identity are both true.
4. Keep CPU, ROCm detection, and optional vLLM serving labelled as separate paths.
5. Pin model identifiers and immutable revisions, construct tokenizer-verified prompts, and persist append-only JSONL.
6. Publish documentation, charts, and a verification report that list only commands and measurements that actually ran.
7. Keep model download explicit. `run` never downloads weights and never spends cloud GPU credit.

## Scope

In scope:

- Shared runner, schemas, metrics, JSONL store, statistics, comparison rules, CLI, and Markdown/PNG reports
- MLX-LM backend for Apple Silicon
- Transformers CUDA and CPU backends
- ROCm detection
- Optional vLLM adapter that is never started automatically
- Unit tests, skip-not-pass integration tests, CI without a GPU
- Public documentation of methods, limitations, and executed evidence

Out of scope:

- Custom GPU kernels
- Hosted SaaS or automatic cloud GPU rental
- Claiming NVIDIA, ROCm, or vLLM as hardware-validated on a Mac with no such device
- Treating Apple unified memory as dedicated VRAM
- Treating MLX 4-bit and bitsandbytes 4-bit as the same implementation
- Production SLO claims from ten measured runs
- Model-quality, safety, or clinical evaluation

## Success criteria

The Apple track is complete only when all of the following are true:

1. `uv run pytest` passes, with hardware tests either executed or explicitly skipped
2. `uv run ruff check .` passes
3. `inference-bench doctor`, `--help`, and `validate-config` run
4. After `prepare-models --profile smoke`, a real MLX smoke run writes successful JSONL
5. After `prepare-models --profile core`, quantisation and context-length experiments complete on Apple Silicon
6. `inference-bench report` writes charts and Markdown from those JSONL files only
7. The verification report lists commands, versions, models, captured metrics, null metrics, and pending NVIDIA/ROCm/vLLM/x86_64 hardware

CUDA implementation is working when unit tests and mocked timing tests pass. CUDA is hardware-validated only after a real NVIDIA run. Cross-platform completion also requires a real x86_64 CPU generation smoke.

## Assumptions

- This repository is a local systems benchmark, not a healthcare system and not a production serving claim
- The publishing host is an Apple M5 Max with 128 GB unified memory and no CUDA device
- Open-weight Qwen checkpoints are used under their recorded Apache-2.0 licences
- Temperature 0 improves repeatability; thermals, caches, and system load still vary
- Missing metrics are stored as JSON `null`, never as zero

## Trade-offs

- A shared runner keeps the experiment contract identical across backends, at the cost of leaving device timing inside each adapter
- Local conversion from one pinned revision keeps the Apple quantisation matrix comparable, at the cost of extra disk and conversion time
- Ten measured runs make the suite practical on one workstation, at the cost of exploratory rather than production percentiles
- Publishing raw JSONL improves auditability, at the cost of a larger repository than a summary-only release

## Limitations

See [limitations.md](limitations.md) and [BLOCKERS.md](BLOCKERS.md). NVIDIA, x86_64 CPU, ROCm, and vLLM hardware validation remain blocked unless a later verification report records those runs.
