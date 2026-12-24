"""Markdown report from real summaries. Recommendations cite run IDs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from inference_bench.reporting.aggregate import aggregate_from_disk, write_summaries
from inference_bench.reporting.charts import write_charts
from inference_bench.storage import iter_raw_records


def generate_report(
    results_dir: Path,
    output_path: Path,
    figures_dir: Path,
) -> dict[str, Any]:
    records = iter_raw_records(results_dir)
    summary = aggregate_from_disk(results_dir)
    experiment_ids = sorted({str(record.get("experiment_id")) for record in records if record.get("experiment_id")})
    written_summaries = []
    for experiment_id in experiment_ids:
        subset = [record for record in records if record.get("experiment_id") == experiment_id]
        from inference_bench.reporting.aggregate import aggregate_records

        written_summaries.append(write_summaries(results_dir, aggregate_records(subset), experiment_id))
    figures = write_charts(summary, figures_dir)
    markdown = render_markdown(summary, records, figures)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    return {
        "report": str(output_path),
        "figures": [str(path) for path in figures],
        "summaries": written_summaries,
        "record_count": len(records),
    }


def render_markdown(
    summary: dict[str, Any],
    records: list[dict[str, Any]],
    figures: list[Path],
) -> str:
    lines = [
        "# LLM inference benchmark report",
        "",
        "This report is generated only from append-only JSONL measurements.",
        "It is a local systems benchmark, not a production serving claim.",
        "",
        f"- Raw records: {summary.get('record_count', 0)}",
        f"- Warm-up records excluded from statistics: {summary.get('warmup_records', 0)}",
        f"- Failed measured runs: {len(summary.get('failed_measured_runs') or [])}",
        "",
        "## Groups",
        "",
    ]
    for group in summary.get("groups") or []:
        metrics = group.get("metrics") or {}
        lines.extend(
            [
                f"### {group.get('experiment_id')} / {group.get('backend')} / "
                f"{group.get('model_id')} / {group.get('quant_bits')} bit / {group.get('prompt_id')}",
                "",
                f"- Successful measured runs: {group.get('successful_measured_runs')}",
                f"- Memory label: {group.get('memory_label')}",
                f"- Median TTFT (ms): {_fmt(metrics, 'ttft_ms')}",
                f"- Median client decode (tokens/s): {_fmt(metrics, 'decode_tps_client')}",
                f"- Median end-to-end latency (ms): {_fmt(metrics, 'e2e_latency_ms')}",
                f"- Median peak backend memory (bytes): {_fmt(metrics, 'backend_memory_peak_bytes')}",
                f"- Run IDs: {', '.join(str(item) for item in group.get('run_ids') or [])}",
                "",
            ]
        )
    lines.extend(["## Recommendations", ""])
    lines.extend(_recommendations(summary))
    lines.extend(["", "## Figures", ""])
    if figures:
        for figure in figures:
            relative = Path("figures") / Path(figure).name
            lines.append(f"### {Path(figure).stem.replace('_', ' ')}")
            lines.append("")
            lines.append(f"![{Path(figure).stem}]({relative.as_posix()})")
            lines.append("")
    else:
        lines.append("No figures were generated because no matching measured groups were present.")
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- Apple unified memory, CUDA VRAM, ROCm memory and CPU RSS are not interchangeable.",
            "- MLX 4-bit and bitsandbytes 4-bit are implementation-specific and only indicatively comparable.",
            "- Ten measured runs do not support production tail-latency claims.",
            "- Prefill throughput is reported only when the runtime exposes a defensible prompt interval.",
            "- A backend is hardware-validated only when this report contains successful measured records from it.",
            "- ROCm and vLLM remain pending unless those backends appear in the raw records.",
            "",
        ]
    )
    backends = sorted({str(record.get("backend")) for record in records})
    lines.append(f"Backends present in raw records: {', '.join(backends) if backends else 'none'}.")
    lines.append("")
    return "\n".join(lines)


def _fmt(metrics: dict[str, Any], field: str) -> str:
    payload = metrics.get(field) or {}
    value = payload.get("median")
    n = payload.get("n")
    if value is None:
        return "unavailable"
    return f"{value:.4f} (n={n})"


def _recommendations(summary: dict[str, Any]) -> list[str]:
    groups = summary.get("groups") or []
    if not groups:
        return ["No successful measured runs were available, so no recommendation is made."]

    def median(group: dict[str, Any], field: str) -> float | None:
        payload = (group.get("metrics") or {}).get(field) or {}
        value = payload.get("median")
        return float(value) if value is not None else None

    core_groups = [
        group
        for group in groups
        if not str(group.get("experiment_id") or "").startswith("smoke")
    ]
    if not core_groups:
        return [
            "Only smoke records were present. Smoke checks the measurement pipeline "
            "and is not used as a core model or hardware recommendation."
        ]

    lines: list[str] = []
    experiments = sorted({str(group.get("experiment_id")) for group in core_groups})
    for experiment_id in experiments:
        subset = [group for group in core_groups if str(group.get("experiment_id")) == experiment_id]
        lines.append(f"### {experiment_id}")
        lines.append("")
        responsiveness = min(
            (group for group in subset if median(group, "ttft_ms") is not None),
            key=lambda group: median(group, "ttft_ms") or 0.0,
            default=None,
        )
        memory = min(
            (group for group in subset if median(group, "backend_memory_peak_bytes") is not None),
            key=lambda group: median(group, "backend_memory_peak_bytes") or 0.0,
            default=None,
        )
        tradeoff = max(
            (group for group in subset if median(group, "decode_tps_client") is not None),
            key=lambda group: median(group, "decode_tps_client") or 0.0,
            default=None,
        )
        if responsiveness:
            lines.append(
                "- Best responsiveness in this experiment: "
                f"{responsiveness.get('model_id')} {responsiveness.get('quant_bits')} bit, "
                f"{responsiveness.get('prompt_id')}, median TTFT "
                f"{median(responsiveness, 'ttft_ms'):.4f} ms. "
                f"Evidence run IDs: {', '.join(str(item) for item in responsiveness.get('run_ids') or [])}."
            )
        if memory:
            lines.append(
                "- Best memory efficiency in this experiment: "
                f"{memory.get('model_id')} {memory.get('quant_bits')} bit, "
                f"{memory.get('prompt_id')}, median peak backend memory "
                f"{median(memory, 'backend_memory_peak_bytes'):.0f} bytes. "
                f"Evidence run IDs: {', '.join(str(item) for item in memory.get('run_ids') or [])}."
            )
        if tradeoff:
            lines.append(
                "- Highest client decode throughput in this experiment: "
                f"{tradeoff.get('model_id')} {tradeoff.get('quant_bits')} bit, "
                f"{tradeoff.get('prompt_id')}, median client decode "
                f"{median(tradeoff, 'decode_tps_client'):.4f} tokens/s. "
                f"Evidence run IDs: {', '.join(str(item) for item in tradeoff.get('run_ids') or [])}."
            )
        lines.append("")
    lines.append(
        "- These recommendations apply only to the measured host, runtime and workload. "
        "They are not a universal hardware ranking. Smoke runs are excluded because they "
        "use a smaller model and a shorter output cap."
    )
    return lines
