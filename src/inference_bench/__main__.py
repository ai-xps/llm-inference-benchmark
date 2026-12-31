"""Module entry point: `python -m inference_bench`.

Some Windows hosts (e.g. Smart App Control / WDAC policies) block the
generated console-script executable in `.venv/Scripts`. Running the package
as a module uses the interpreter directly and avoids that block. The Typer
app is identical to the `inference-bench` script.
"""

from inference_bench.cli import app

if __name__ == "__main__":
    app()
