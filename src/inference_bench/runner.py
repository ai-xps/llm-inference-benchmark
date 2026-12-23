"""Shared benchmark orchestrator. Backends own device-specific timing."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from inference_bench.backends.base import Backend
from inference_bench.backends.registry import create_backend, require_available
from inference_bench.config import load_experiment_config
from inference_bench.environment import inspect_environment, write_environment_snapshot
from inference_bench.memory_monitor import process_rss_bytes
from inference_bench.metrics import (
    decode_tps_client,
    decode_tps_runtime,
    e2e_latency_ms,
    prefill_tps_runtime,
    ttft_ms,
)
from inference_bench.prompts import build_prompt_to_token_target
from inference_bench.schemas import ExperimentConfig, ModelSpec, RunRecord
from inference_bench.storage import (
    append_record,
    new_batch_id,
    raw_jsonl_path,
    utc_stamp,
    write_json,
)
from inference_bench.timing import now_ns

LOGGER = logging.getLogger("inference_bench")


def run_experiment(
    config_path: Path,
    *,
    output_dir: Path | None = None,
    backend: Backend | None = None,
) -> dict[str, Any]:
    config = load_experiment_config(config_path)
    destination = Path(output_dir) if output_dir is not None else Path(config.output_dir)
    env = inspect_environment()
    snapshot_path = write_environment_snapshot(destination)
    adapter = backend if backend is not None else create_backend(config.backend)
    require_available(adapter)

    batch_id = new_batch_id()
    stamp = utc_stamp()
    jsonl_path = raw_jsonl_path(destination, config.experiment_id, batch_id, stamp)
    config_snapshot = destination / "processed" / config.experiment_id / f"{stamp}_{batch_id}_config.json"
    write_json(config_snapshot, config.model_dump(mode="json"))

    successes = 0
    failures = 0
    for model in config.models:
        load_result = adapter.load(model)
        try:
            for prompt_spec in config.prompts:
                prepared = build_prompt_to_token_target(
                    prompt_id=prompt_spec.prompt_id,
                    target_tokens=prompt_spec.target_input_tokens,
                    render=adapter.render_chat,
                    count_tokens=adapter.count_tokens,
                    enable_thinking=config.enable_thinking,
                )
                total = config.warmup_count + config.measurement_count
                for index in range(total):
                    warmup = index < config.warmup_count
                    record = _run_one(
                        adapter=adapter,
                        config=config,
                        model=model,
                        prepared=prepared,
                        warmup=warmup,
                        load_time_ms=load_result.load_time_ms,
                        model_size_bytes=load_result.model_size_bytes,
                        tokenizer_id=load_result.tokenizer_id,
                        env=env,
                        batch_id=batch_id,
                        config_snapshot_path=str(config_snapshot),
                    )
                    append_record(jsonl_path, record)
                    if record.success:
                        successes += 1
                    else:
                        failures += 1
        finally:
            adapter.unload()

    summary = {
        "experiment_id": config.experiment_id,
        "batch_id": batch_id,
        "jsonl_path": str(jsonl_path),
        "environment_snapshot": str(snapshot_path),
        "successes": successes,
        "failures": failures,
        "backend": config.backend,
    }
    LOGGER.info("experiment finished: %s", summary)
    return summary


def _run_one(
    *,
    adapter: Backend,
    config: ExperimentConfig,
    model: ModelSpec,
    prepared: Any,
    warmup: bool,
    load_time_ms: float,
    model_size_bytes: int | None,
    tokenizer_id: str | None,
    env: dict[str, Any],
    batch_id: str,
    config_snapshot_path: str,
) -> RunRecord:
    rss_before = process_rss_bytes()
    rss_peak = rss_before
    before = adapter.memory_snapshot()
    request_start = now_ns()
    first_token_ns: int | None = None
    last_token_ns: int | None = None
    completion_ns: int | None = None
    pieces: list[str] = []
    output_tokens = 0
    finish_reason: str | None = None
    runtime_prompt_tokens: int | None = None
    runtime_prompt_tps: float | None = None
    runtime_generation_tokens: int | None = None
    runtime_generation_tps: float | None = None
    error_type: str | None = None
    error_message: str | None = None
    success = False

    try:
        for event in adapter.generate_stream(
            prepared.rendered,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            seed=config.seed,
        ):
            now = now_ns()
            rss_peak = max(rss_peak, process_rss_bytes())
            if event.runtime_prompt_tokens is not None:
                runtime_prompt_tokens = event.runtime_prompt_tokens
            if event.runtime_prompt_tps is not None:
                runtime_prompt_tps = event.runtime_prompt_tps
            if event.runtime_generation_tps is not None:
                runtime_generation_tps = event.runtime_generation_tps
            if event.runtime_generation_tokens is not None:
                runtime_generation_tokens = event.runtime_generation_tokens
            observed_token = event.token_id is not None or (bool(event.text) and not event.is_final)
            if observed_token:
                if first_token_ns is None:
                    first_token_ns = now
                last_token_ns = now
            if event.text:
                pieces.append(event.text)
            if event.is_final:
                finish_reason = event.finish_reason
                completion_ns = now
        if completion_ns is None:
            completion_ns = now_ns()
        generated = "".join(pieces)
        if runtime_generation_tokens is not None:
            output_tokens = runtime_generation_tokens
        elif generated:
            output_tokens = adapter.count_output_tokens(generated)
        else:
            output_tokens = 0
        success = True
    except Exception as exc:  # noqa: BLE001 - failures are persisted, not swallowed
        error_type = type(exc).__name__
        error_message = str(exc)
        completion_ns = now_ns()
        LOGGER.exception("benchmark request failed")

    after = adapter.memory_snapshot()
    provenance = {
        "ttft": "client_observed",
        "e2e_latency": "client_observed",
        "decode_tps_client": "client_observed",
        "decode_tps_runtime": "runtime_reported" if runtime_generation_tps else "unavailable",
        "prefill_tps_runtime": (
            "runtime_reported"
            if prefill_tps_runtime(runtime_prompt_tokens, runtime_prompt_tps) is not None
            else "unavailable"
        ),
        "memory": "backend_and_process",
    }
    return RunRecord(
        run_id=uuid4().hex,
        experiment_id=config.experiment_id,
        batch_id=batch_id,
        timestamp_utc=datetime.now(UTC).isoformat(),
        host_id=str(env["host_id"]),
        os_name=str(env["os_name"]),
        os_version=str(env["os_version"]),
        arch=str(env["arch"]),
        hardware={
            "chip": env.get("chip"),
            "memory_total_bytes": env.get("memory_total_bytes"),
            "cuda": env.get("cuda"),
            "mlx": env.get("mlx"),
        },
        backend=config.backend,
        runtime_versions=adapter.runtime_metadata(),
        model_id=model.model_id,
        model_revision=model.revision,
        tokenizer_id=tokenizer_id,
        quant_method=model.quant_method,
        quant_bits=model.quant_bits,
        quant_group_size=model.quant_group_size,
        compute_dtype=model.compute_dtype,
        prompt_id=prepared.prompt_id,
        prompt_sha256=prepared.prompt_sha256,
        requested_input_tokens=prepared.requested_input_tokens,
        actual_input_tokens=prepared.actual_input_tokens,
        actual_output_tokens=output_tokens if success else None,
        warmup=warmup,
        concurrency=config.concurrency,
        temperature=config.temperature,
        seed=config.seed,
        max_tokens=config.max_tokens,
        enable_thinking=config.enable_thinking,
        load_time_ms=load_time_ms,
        ttft_ms=ttft_ms(request_start, first_token_ns) if success else None,
        prefill_tps_runtime=prefill_tps_runtime(runtime_prompt_tokens, runtime_prompt_tps)
        if success
        else None,
        decode_tps_client=decode_tps_client(output_tokens, first_token_ns, last_token_ns)
        if success
        else None,
        decode_tps_runtime=decode_tps_runtime(runtime_generation_tps) if success else None,
        e2e_latency_ms=e2e_latency_ms(request_start, completion_ns) if success else None,
        process_rss_before_bytes=rss_before,
        process_rss_peak_bytes=rss_peak,
        backend_memory_active_bytes=after.backend_memory_active_bytes,
        backend_memory_cache_bytes=after.backend_memory_cache_bytes,
        backend_memory_peak_bytes=after.backend_memory_peak_bytes,
        accelerator_name=after.accelerator_name,
        accelerator_memory_total_bytes=after.accelerator_memory_total_bytes,
        accelerator_memory_free_bytes=after.accelerator_memory_free_bytes,
        system_memory_available_bytes=after.system_memory_available_bytes,
        model_size_bytes=model_size_bytes,
        success=success,
        error_type=error_type,
        error_message=error_message,
        finish_reason=finish_reason,
        metric_provenance=provenance,
        config_snapshot_path=config_snapshot_path,
        cpu_percent=after.cpu_percent if after.cpu_percent is not None else before.cpu_percent,
        memory_pressure=after.memory_pressure,
    )
