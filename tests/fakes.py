"""Fake backend for hardware-independent tests. Never used as a hardware result."""

from __future__ import annotations

from collections.abc import Iterator

from inference_bench.backends.base import BackendCapabilities
from inference_bench.prompts import apply_template_fallback
from inference_bench.schemas import LoadResult, MemorySnapshot, ModelSpec, StreamEvent


class WhitespaceTokenizer:
    def encode(self, text: str, add_special_tokens: bool = False) -> list[int]:
        return [index for index, _token in enumerate(text.split())]

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True, **kwargs):
        parts = [f"{message['role']}: {message['content']}" for message in messages]
        if add_generation_prompt:
            parts.append("assistant:")
        return "\n".join(parts)


class FakeBackend:
    name = "fake"

    def __init__(self, *, fail: bool = False, tokens: int = 4) -> None:
        self.fail = fail
        self.tokens = tokens
        self.loaded = False
        self.tokenizer = WhitespaceTokenizer()
        self.reset_count = 0

    def capabilities(self) -> BackendCapabilities:
        return BackendCapabilities(
            name=self.name,
            available=True,
            reason="fake backend for unit tests",
            device_label="fake",
        )

    def load(self, model: ModelSpec) -> LoadResult:
        self.loaded = True
        return LoadResult(load_time_ms=1.5, model_size_bytes=1024, tokenizer_id=model.tokenizer_id)

    def unload(self) -> None:
        self.loaded = False

    def render_chat(self, messages: list[dict[str, str]], enable_thinking: bool) -> str:
        return apply_template_fallback(self.tokenizer, messages, enable_thinking)

    def count_tokens(self, text: str) -> int:
        return max(len(text.split()), 1)

    def encode_token_ids(self, text: str) -> list[int]:
        return self.tokenizer.encode(text)

    def count_output_tokens(self, text: str) -> int:
        return self.count_tokens(text)

    def reset_measurement_stats(self) -> None:
        self.reset_count += 1

    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int,
        temperature: float,
        seed: int,
        timeout_s: float | None = None,
    ) -> Iterator[StreamEvent]:
        del timeout_s
        if self.fail:
            raise RuntimeError("simulated backend failure")
        count = min(self.tokens, max_tokens)
        for index in range(count):
            yield StreamEvent(
                text=f"tok{index} ",
                token_id=index + 1,
                event_kind="token",
                is_final=False,
                runtime_prompt_tokens=len(prompt.split()),
                runtime_prompt_tps=100.0,
                runtime_generation_tokens=index + 1,
                runtime_generation_tps=50.0,
            )
        yield StreamEvent(text="", is_final=True, finish_reason="length", runtime_generation_tokens=count)

    def runtime_metadata(self) -> dict[str, str | None]:
        return {"fake": "1"}

    def memory_snapshot(self) -> MemorySnapshot:
        return MemorySnapshot(
            process_rss_bytes=2048,
            backend_memory_active_bytes=4096,
            backend_memory_cache_bytes=512,
            backend_memory_peak_bytes=8192,
            accelerator_name="fake",
            system_memory_available_bytes=10_000,
        )
