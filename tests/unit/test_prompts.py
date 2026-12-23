import pytest
from tests.fakes import FakeBackend

from inference_bench.errors import PromptConstructionError
from inference_bench.prompts import build_prompt_to_token_target


def test_prompt_reaches_target_within_tolerance() -> None:
    backend = FakeBackend()
    prepared = build_prompt_to_token_target(
        prompt_id="unit-32",
        target_tokens=32,
        render=backend.render_chat,
        count_tokens=backend.count_tokens,
        enable_thinking=False,
    )
    assert abs(prepared.actual_input_tokens - 32) <= 1
    assert prepared.prompt_sha256
    assert "You are a helpful assistant." in prepared.rendered


def test_tiny_target_rejected() -> None:
    backend = FakeBackend()
    with pytest.raises(PromptConstructionError):
        build_prompt_to_token_target(
            prompt_id="tiny",
            target_tokens=2,
            render=backend.render_chat,
            count_tokens=backend.count_tokens,
            enable_thinking=False,
        )
