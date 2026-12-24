"""Typed configuration and result schemas. Missing metrics are null, never zero."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

BackendName = Literal["mlx", "transformers", "cpu", "vllm", "rocm"]


class ModelSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_id: str
    revision: str
    local_path: str
    tokenizer_id: str | None = None
    quant_method: str | None = None
    quant_bits: int | None = None
    quant_group_size: int | None = None
    quant_type: str | None = None
    double_quant: bool | None = None
    llm_int8_threshold: float | None = None
    compute_dtype: str = "bfloat16"

    @field_validator("revision")
    @classmethod
    def revision_must_be_pinned(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 7:
            raise ValueError("model revision must be an immutable commit hash, not a moving tag")
        return cleaned


class PromptSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt_id: str
    target_input_tokens: int = Field(gt=0)


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    backend: BackendName
    models: list[ModelSpec]
    prompts: list[PromptSpec]
    warmup_count: int = Field(default=2, ge=0)
    measurement_count: int = Field(default=10, ge=1)
    concurrency: int = Field(default=1, ge=1)
    temperature: float = Field(default=0.0, ge=0.0)
    seed: int = 0
    max_tokens: int = Field(default=128, ge=1)
    enable_thinking: bool = False
    output_dir: str = "results"
    request_timeout_s: float = Field(default=300.0, gt=0)

    @model_validator(mode="after")
    def require_models_and_prompts(self) -> ExperimentConfig:
        if not self.models:
            raise ValueError("at least one model is required")
        if not self.prompts:
            raise ValueError("at least one prompt is required")
        if self.concurrency != 1:
            raise ValueError("this release supports concurrency=1 only")
        return self


class MemorySnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    process_rss_bytes: int | None = None
    backend_memory_active_bytes: int | None = None
    backend_memory_cache_bytes: int | None = None
    backend_memory_peak_bytes: int | None = None
    accelerator_name: str | None = None
    accelerator_memory_total_bytes: int | None = None
    accelerator_memory_free_bytes: int | None = None
    system_memory_available_bytes: int | None = None
    memory_pressure: str | None = None
    cpu_percent: float | None = None


class StreamEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = ""
    token_id: int | None = None
    event_kind: str = "token"
    is_final: bool = False
    finish_reason: str | None = None
    runtime_prompt_tokens: int | None = None
    runtime_prompt_tps: float | None = None
    runtime_generation_tokens: int | None = None
    runtime_generation_tps: float | None = None
    runtime_peak_memory_gb: float | None = None


class LoadResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    load_time_ms: float
    model_size_bytes: int | None = None
    tokenizer_id: str | None = None


class RunRecord(BaseModel):
    """One append-only JSONL observation. Unavailable metrics stay null."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    experiment_id: str
    batch_id: str
    timestamp_utc: str
    host_id: str
    os_name: str
    os_version: str
    arch: str
    hardware: dict[str, Any]
    backend: str
    runtime_versions: dict[str, str | None]
    model_id: str
    model_revision: str
    tokenizer_id: str | None
    quant_method: str | None
    quant_bits: int | None
    quant_group_size: int | None
    compute_dtype: str | None
    prompt_id: str
    prompt_sha256: str
    requested_input_tokens: int
    actual_input_tokens: int
    actual_output_tokens: int | None
    warmup: bool
    concurrency: int
    temperature: float
    seed: int
    max_tokens: int
    enable_thinking: bool
    load_time_ms: float | None
    ttft_ms: float | None
    prefill_tps_runtime: float | None
    decode_tps_client: float | None
    decode_tps_runtime: float | None
    e2e_latency_ms: float | None
    process_rss_before_bytes: int | None
    process_rss_peak_bytes: int | None
    backend_memory_active_bytes: int | None
    backend_memory_cache_bytes: int | None
    backend_memory_peak_bytes: int | None
    accelerator_name: str | None
    accelerator_memory_total_bytes: int | None
    accelerator_memory_free_bytes: int | None
    system_memory_available_bytes: int | None
    model_size_bytes: int | None
    success: bool
    error_type: str | None
    error_message: str | None
    finish_reason: str | None
    metric_provenance: dict[str, str]
    config_snapshot_path: str | None
    cpu_percent: float | None = None
    memory_pressure: str | None = None
    git_commit: str | None = None
    git_dirty: bool | None = None
    config_sha256: str | None = None
    prompt_token_ids_sha256: str | None = None
    quant_type: str | None = None
    double_quant: bool | None = None
    llm_int8_threshold: float | None = None
    quant_config: dict[str, Any] | None = None
    decode_event_kind: str | None = None
    request_timeout_s: float | None = None
