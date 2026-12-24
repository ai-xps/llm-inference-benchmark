# Architecture

The benchmark uses one shared engine and hardware-specific adapters.

```text
CLI -> validated YAML config -> environment doctor -> shared runner
                                                    |-- MLX backend
                                                    |-- Transformers CUDA backend
                                                    |-- CPU Transformers backend
                                                    |-- ROCm Transformers backend
                                                    |-- optional vLLM adapter
                                                    v
                                         metrics + memory snapshots
                                                    v
                                         append-only JSONL
                                                    v
                                         statistics, charts, Markdown
```

## Shared engine

The runner loads configuration, checks backend capability, loads a local model, measures cold-start separately, executes warm-ups and measured requests, records failures, and appends JSONL. It does not contain MLX or CUDA timing logic.

Main modules:

- `cli.py` — Typer commands
- `config.py` and `schemas.py` — typed YAML and result records
- `runner.py` — orchestration and persistence
- `prompts.py` — tokenizer-verified prompt construction
- `metrics.py` and `timing.py` — client-observed clocks
- `storage.py` — append-only JSONL
- `statistics.py` and `comparison.py` — summaries and eligibility
- `reporting/` — aggregation, charts, and Markdown
- `environment.py` — host snapshot with a hashed host id

## Adapters

- `mlx`: MLX-LM streaming generation on Apple Silicon unified memory
- `transformers`: Hugging Face Transformers with CUDA synchronisation when `torch.cuda.is_available()` and a real device identity are both true
- `cpu`: the same Transformers path forced onto CPU and labelled CPU
- `rocm`: Transformers on a HIP/ROCm device; never labelled NVIDIA CUDA
- `vllm`: optional serving adapter; never started automatically and never mixed with single-request Transformers results

The fake backend lives in tests and never ships as a claimed hardware result.

## Persistence

Raw records live under `results/raw/<experiment_id>/`. Each run also writes `results/environment/` and a config snapshot under `results/processed/`. Derived CSV and JSON can be regenerated. Reports never invent measurements.

`host_id` is a SHA-256 of hostname plus machine UUID. Serial numbers are not stored. The public snapshot records the Python executable name, not a home-directory path.

## Failure behaviour

- Invalid config exits 1
- Unavailable requested backend exits 2
- Missing local weights exit 3
- Failed or out-of-memory generations stay in JSONL with null metrics
