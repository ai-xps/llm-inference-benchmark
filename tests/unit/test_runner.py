from pathlib import Path

import yaml
from tests.fakes import FakeBackend

from inference_bench.runner import run_experiment
from inference_bench.storage import read_jsonl


def test_runner_persists_warmup_and_failures(tmp_path: Path) -> None:
    config = yaml.safe_load(Path("configs/quick.yaml").read_text(encoding="utf-8"))
    config["backend"] = "cpu"
    config["experiment_id"] = "unit-fake"
    config["warmup_count"] = 1
    config["measurement_count"] = 2
    config["prompts"][0]["target_input_tokens"] = 32
    path = tmp_path / "cfg.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    summary = run_experiment(path, output_dir=tmp_path, backend=FakeBackend())
    rows = read_jsonl(Path(summary["jsonl_path"]))
    assert summary["successes"] == 3
    assert any(row["warmup"] for row in rows)
    assert all(row["prefill_tps_runtime"] == 100.0 for row in rows)

    failed = run_experiment(path, output_dir=tmp_path / "fail", backend=FakeBackend(fail=True))
    failed_rows = read_jsonl(Path(failed["jsonl_path"]))
    assert failed["failures"] == 3
    assert all(row["success"] is False for row in failed_rows)
    assert all(row["ttft_ms"] is None for row in failed_rows)
    assert rows[0]["config_sha256"]
    assert rows[0]["prompt_token_ids_sha256"]
    assert rows[0]["decode_event_kind"] == "token"
