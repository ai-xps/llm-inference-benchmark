"""Command-line interface. Models are never downloaded by `run`."""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import typer

from inference_bench.backends.registry import create_backend, list_backends
from inference_bench.config import list_config_files, load_experiment_config
from inference_bench.environment import inspect_environment
from inference_bench.errors import InferenceBenchError
from inference_bench.prepare import prepare_models
from inference_bench.reporting.report import generate_report
from inference_bench.runner import run_experiment

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Cross-platform LLM inference benchmark. Run never downloads models.",
)


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )


def _fail(exc: Exception) -> None:
    if isinstance(exc, InferenceBenchError):
        typer.secho(str(exc), err=True, fg=typer.colors.RED)
        raise typer.Exit(exc.exit_code) from exc
    typer.secho(str(exc), err=True, fg=typer.colors.RED)
    raise typer.Exit(1) from exc


@app.callback()
def _root() -> None:
    _configure_logging()


@app.command()
def doctor(
    backend: str | None = typer.Option(
        None, help="Optional backend to require: mlx, transformers, cpu, rocm, vllm"
    ),
) -> None:
    """Inspect the host and installed runtimes."""
    snapshot = inspect_environment()
    typer.echo(json.dumps(snapshot, indent=2))
    if backend is None:
        raise typer.Exit(0)
    if backend not in list_backends():
        typer.secho(f"unknown backend: {backend}", err=True)
        raise typer.Exit(1)
    adapter = create_backend(backend)
    caps = adapter.capabilities()
    typer.echo(f"backend={caps.name} available={caps.available} reason={caps.reason}")
    if not caps.available:
        raise typer.Exit(2)


@app.command("validate-config")
def validate_config(path: Path = typer.Argument(..., exists=False, readable=True)) -> None:
    """Validate an experiment YAML file."""
    try:
        config = load_experiment_config(path)
    except Exception as exc:  # noqa: BLE001
        _fail(exc)
        return
    typer.echo(f"valid: {config.experiment_id} backend={config.backend}")


@app.command("list-configs")
def list_configs() -> None:
    """List experiment configuration files."""
    files = list_config_files(Path.cwd())
    if not files:
        typer.echo("no configuration files found")
        return
    for path in files:
        typer.echo(str(path))


@app.command("prepare-models")
def prepare_models_command(
    profile: str = typer.Option(..., help="smoke, core, or scaling"),
) -> None:
    """Download pinned revisions and convert locally. This is the only download path."""
    if profile not in {"smoke", "core", "scaling"}:
        typer.secho("profile must be smoke, core, or scaling", err=True)
        raise typer.Exit(1)
    try:
        result = prepare_models(profile)  # type: ignore[arg-type]
    except Exception as exc:  # noqa: BLE001
        _fail(exc)
        return
    typer.echo(json.dumps(result, indent=2))


@app.command()
def run(
    config: Path = typer.Option(..., "--config", exists=False, readable=True),
    output_dir: Path | None = typer.Option(None, "--output-dir"),
) -> None:
    """Run a benchmark from a validated config. Missing weights exit 3."""
    try:
        summary = run_experiment(config, output_dir=output_dir)
    except Exception as exc:  # noqa: BLE001
        _fail(exc)
        return
    typer.echo(json.dumps(summary, indent=2))
    if summary.get("failures"):
        raise typer.Exit(1)


@app.command()
def report(
    results_dir: Path = typer.Option(Path("results"), "--results-dir"),
    output: Path = typer.Option(Path("reports/benchmark_report.md"), "--output"),
) -> None:
    """Generate CSV, JSON, charts and Markdown from raw JSONL."""
    try:
        payload = generate_report(results_dir, output, Path("reports/figures"))
    except Exception as exc:  # noqa: BLE001
        _fail(exc)
        return
    typer.echo(json.dumps(payload, indent=2, default=str))


def main() -> None:
    app()
