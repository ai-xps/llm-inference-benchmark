# Troubleshooting

## `run` exits with status 3

Weights are missing. Download is explicit:

```bash
uv run inference-bench prepare-models --profile smoke
```

## `doctor --backend transformers` exits with status 2

CUDA is unavailable. Importing PyTorch is not enough. This Mac is expected to report CUDA as unavailable.

## `scripts/run_cpu_x86.sh` exits with status 2

The script refuses any architecture other than `x86_64` or `amd64`. Apple arm64 CPU mode is not an x86_64 baseline.

## MLX import fails

Use Python 3.12 and install the Apple extra:

```bash
uv sync --extra dev --extra apple
```

## Conversion refuses to write

`mlx_lm.convert` will not overwrite an existing output directory. Move or delete the old converted directory yourself if you intend to rebuild it. The prepare command leaves an existing conversion untouched.

## Prompt construction fails

The tokenizer could not hit the requested length within one token. Check that the local model includes its tokenizer files.

## Charts are empty

`report` draws only from raw JSONL. Run an experiment first. Experiment C charts appear only after scaling results exist.
