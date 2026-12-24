"""Charts generated only from measured groups. Platforms stay on separate views."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

# Notebook hosts such as Colab set MPLBACKEND to an inline module that this
# CLI environment does not ship. Force Agg before matplotlib reads that value.
os.environ["MPLBACKEND"] = "Agg"

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def write_charts(summary: dict[str, Any], figures_dir: Path) -> list[Path]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    groups = summary.get("groups") or []
    written.extend(_quant_charts(groups, figures_dir))
    written.extend(_context_charts(groups, figures_dir))
    written.extend(_scaling_chart(groups, figures_dir))
    written.extend(_latency_distribution(groups, figures_dir))
    return written


def _median(group: dict[str, Any], field: str) -> float | None:
    payload = (group.get("metrics") or {}).get(field) or {}
    value = payload.get("median")
    return float(value) if value is not None else None


def _quant_charts(groups: list[dict[str, Any]], figures_dir: Path) -> list[Path]:
    quant_groups = [
        group
        for group in groups
        if str(group.get("experiment_id", "")).startswith("quantisation")
    ]
    if not quant_groups:
        return []
    backends = sorted({str(group.get("backend")) for group in quant_groups})
    paths: list[Path] = []
    for backend in backends:
        subset = sorted(
            [group for group in quant_groups if group.get("backend") == backend],
            key=lambda item: int(item.get("quant_bits") or 0),
        )
        paths.append(
            _bar_chart(
                subset,
                figures_dir / f"quantisation_decode_{backend}.png",
                title=f"Quantisation versus client decode throughput ({backend})",
                ylabel="Decode throughput (tokens/s)",
                field="decode_tps_client",
                xlabel="Quantisation bits",
            )
        )
        paths.append(
            _bar_chart(
                subset,
                figures_dir / f"quantisation_memory_{backend}.png",
                title=f"Quantisation versus backend peak memory ({backend})",
                ylabel="Peak backend memory (bytes)",
                field="backend_memory_peak_bytes",
                xlabel="Quantisation bits",
            )
        )
    return paths


def _context_charts(groups: list[dict[str, Any]], figures_dir: Path) -> list[Path]:
    context_groups = [
        group for group in groups if str(group.get("experiment_id", "")).startswith("context-length")
    ]
    if not context_groups:
        return []
    backends = sorted({str(group.get("backend")) for group in context_groups})
    paths: list[Path] = []
    for backend in backends:
        subset = sorted(
            [group for group in context_groups if group.get("backend") == backend],
            key=lambda item: int(item.get("requested_input_tokens") or 0),
        )
        paths.append(
            _line_chart(
                subset,
                figures_dir / f"context_ttft_{backend}.png",
                title=f"Context length versus TTFT ({backend})",
                ylabel="TTFT (ms)",
                field="ttft_ms",
            )
        )
        paths.append(
            _line_chart(
                subset,
                figures_dir / f"context_e2e_{backend}.png",
                title=f"Context length versus end-to-end latency ({backend})",
                ylabel="End-to-end latency (ms)",
                field="e2e_latency_ms",
            )
        )
    return paths


def _scaling_chart(groups: list[dict[str, Any]], figures_dir: Path) -> list[Path]:
    scaling = [group for group in groups if str(group.get("experiment_id", "")).startswith("model-scaling")]
    if not scaling:
        return []
    path = figures_dir / "model_scaling_throughput.png"
    labels = [f"{group.get('model_id')} {group.get('quant_bits')}bit" for group in scaling]
    values = [_median(group, "decode_tps_client") or 0.0 for group in scaling]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(labels, values)
    ax.set_title("Model scaling versus client decode throughput")
    ax.set_xlabel("Model")
    ax.set_ylabel("Decode throughput (tokens/s)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return [path]


def _latency_distribution(groups: list[dict[str, Any]], figures_dir: Path) -> list[Path]:
    if not groups:
        return []
    path = figures_dir / "latency_distribution.png"
    labels = []
    values = []
    for group in groups:
        median = _median(group, "e2e_latency_ms")
        if median is None:
            continue
        labels.append(f"{group.get('experiment_id')}:{group.get('prompt_id')}:{group.get('quant_bits')}")
        values.append(median)
    if not values:
        return []
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(range(len(values)), values)
    ax.set_xticks(range(len(values)), labels, rotation=45, ha="right")
    ax.set_title("Median end-to-end latency by measured group")
    ax.set_xlabel("Experiment group")
    ax.set_ylabel("End-to-end latency (ms)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return [path]


def _bar_chart(
    groups: list[dict[str, Any]],
    path: Path,
    *,
    title: str,
    ylabel: str,
    field: str,
    xlabel: str,
) -> Path:
    labels = [str(int(group.get("quant_bits") or 0)) for group in groups]
    values = [_median(group, field) or 0.0 for group in groups]
    positions = list(range(len(labels)))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(positions, values)
    ax.set_xticks(positions, labels)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def _line_chart(
    groups: list[dict[str, Any]],
    path: Path,
    *,
    title: str,
    ylabel: str,
    field: str,
) -> Path:
    xs = [int(group.get("requested_input_tokens") or 0) for group in groups]
    ys = [_median(group, field) or 0.0 for group in groups]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(xs, ys, marker="o")
    ax.set_title(title)
    ax.set_xlabel("Requested input tokens")
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path
