from pathlib import Path

import pytest

from inference_bench.backends.mlx_backend import MlxBackend
from inference_bench.runner import run_experiment
from inference_bench.storage import read_jsonl

pytestmark = pytest.mark.integration


def test_mlx_smoke_generation(tmp_path: Path) -> None:
    backend = MlxBackend()
    caps = backend.capabilities()
    weights = Path("models/Qwen2.5-1.5B-Instruct-mlx-4bit")
    if not caps.available:
        pytest.skip(f"MLX unavailable: {caps.reason}")
    if not weights.exists():
        pytest.skip("smoke weights missing; run inference-bench prepare-models --profile smoke")
    summary = run_experiment(Path("configs/quick.yaml"), output_dir=tmp_path, backend=backend)
    rows = read_jsonl(Path(summary["jsonl_path"]))
    measured = [row for row in rows if not row["warmup"]]
    assert measured
    assert all(row["success"] for row in measured)
    assert all(row["backend"] == "mlx" for row in measured)
    assert all(row["ttft_ms"] is not None for row in measured)
