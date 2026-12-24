from collections.abc import Iterator
from pathlib import Path

import yaml
from tests.fakes import FakeBackend

from inference_bench.runner import run_experiment
from inference_bench.schemas import StreamEvent
from inference_bench.storage import read_jsonl


class ChunkBackend(FakeBackend):
    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
        timeout_s: float | None = None,
    ) -> Iterator[StreamEvent]:
        del prompt, max_tokens, temperature, seed, timeout_s
        yield StreamEvent(text="hello world", token_id=None, event_kind="chunk", is_final=False)
        yield StreamEvent(text="", is_final=True, finish_reason="stop", event_kind="final")


def _config(tmp_path: Path) -> Path:
    config = yaml.safe_load(Path("configs/quick.yaml").read_text(encoding="utf-8"))
    config["backend"] = "cpu"
    config["experiment_id"] = "unit-tokens"
    config["warmup_count"] = 0
    config["measurement_count"] = 1
    config["prompts"][0]["target_input_tokens"] = 32
    path = tmp_path / "cfg.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    return path


def test_chunk_events_do_not_produce_token_decode(tmp_path: Path) -> None:
    summary = run_experiment(_config(tmp_path), output_dir=tmp_path, backend=ChunkBackend())
    rows = read_jsonl(Path(summary["jsonl_path"]))
    assert rows[0]["success"] is True
    assert rows[0]["decode_tps_client"] is None
    assert rows[0]["decode_event_kind"] == "chunk"
    assert rows[0]["metric_provenance"]["decode_tps_client"] == "unavailable"


def test_reset_is_called_before_each_request(tmp_path: Path) -> None:
    backend = FakeBackend()
    run_experiment(_config(tmp_path), output_dir=tmp_path, backend=backend)
    assert backend.reset_count == 1
