from typer.testing import CliRunner

from inference_bench.cli import app

runner = CliRunner()


def test_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "doctor" in result.stdout


def test_validate_config() -> None:
    result = runner.invoke(app, ["validate-config", "configs/quick.yaml"])
    assert result.exit_code == 0
    assert "smoke-apple" in result.stdout


def test_validate_invalid_config(tmp_path) -> None:
    path = tmp_path / "bad.yaml"
    path.write_text("experiment_id: x\n", encoding="utf-8")
    result = runner.invoke(app, ["validate-config", str(path)])
    assert result.exit_code == 1


def test_list_configs() -> None:
    result = runner.invoke(app, ["list-configs"])
    assert result.exit_code == 0
    assert "quick.yaml" in result.stdout


def test_doctor_runs() -> None:
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "host_id" in result.stdout
    assert "serial" not in result.stdout.lower()
    assert "/Users/" not in result.stdout
