"""Deterministic prompt construction with tokenizer-verified lengths."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass

from inference_bench.errors import PromptConstructionError

SYSTEM_PROMPT = "You are a helpful assistant."
USER_PREFIX = "Summarise the following technical notes."
# Public-domain technical filler. Repeated until the tokenizer hits the target.
FILLER_PARAGRAPH = (
    "A compiler translates source code into a lower-level representation. "
    "The front end checks syntax and builds an intermediate form. "
    "The optimiser rewrites that form to reduce work. "
    "The back end emits machine instructions for a target processor. "
    "Each stage must preserve the observable behaviour of the original program."
)

CountFn = Callable[[str], int]
RenderFn = Callable[[list[dict[str, str]], bool], str]


@dataclass(frozen=True)
class PreparedPrompt:
    prompt_id: str
    rendered: str
    prompt_sha256: str
    requested_input_tokens: int
    actual_input_tokens: int


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def apply_template_fallback(tokenizer: object, messages: list[dict[str, str]], enable_thinking: bool) -> str:
    from inference_bench.backends.chat import apply_chat_template

    return apply_chat_template(tokenizer, messages, enable_thinking)


def render_user_body(repeat_count: int, extra_chars: int = 0) -> str:
    body = USER_PREFIX + " " + ((FILLER_PARAGRAPH + " ") * max(repeat_count, 0))
    if extra_chars > 0:
        body += FILLER_PARAGRAPH[:extra_chars]
    return body.strip()


def build_messages(user_body: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_body},
    ]


def build_prompt_to_token_target(
    *,
    prompt_id: str,
    target_tokens: int,
    render: RenderFn,
    count_tokens: CountFn,
    enable_thinking: bool,
    tolerance: int = 1,
) -> PreparedPrompt:
    """Expand or trim filler until the chat-templated prompt matches the target.

    Token counts include the system prompt, chat template and generation prefix.
    The match must be within `tolerance` tokens or construction fails.
    """
    if target_tokens < 8:
        raise PromptConstructionError("target_input_tokens must be at least 8")

    def measure(repeat_count: int, extra_chars: int = 0) -> tuple[str, int]:
        rendered = render(build_messages(render_user_body(repeat_count, extra_chars)), enable_thinking)
        return rendered, count_tokens(rendered)

    low = 0
    high = 1
    rendered, n_tokens = measure(high)
    guard = 0
    while n_tokens < target_tokens - tolerance:
        high *= 2
        rendered, n_tokens = measure(high)
        guard += 1
        if guard > 24:
            raise PromptConstructionError(
                f"could not reach {target_tokens} tokens for prompt {prompt_id}"
            )

    best_rendered, best_count = rendered, n_tokens
    while low <= high:
        mid = (low + high) // 2
        candidate, count = measure(mid)
        if abs(count - target_tokens) < abs(best_count - target_tokens):
            best_rendered, best_count = candidate, count
        if count < target_tokens:
            low = mid + 1
        elif count > target_tokens:
            high = mid - 1
        else:
            best_rendered, best_count = candidate, count
            break

    if abs(best_count - target_tokens) > tolerance:
        # Fine-tune by trimming characters from the last filler copy.
        repeat_guess = max(low - 1, 0)
        for extra in range(0, len(FILLER_PARAGRAPH) + 1):
            candidate, count = measure(repeat_guess, extra)
            if abs(count - target_tokens) < abs(best_count - target_tokens):
                best_rendered, best_count = candidate, count
            if abs(count - target_tokens) <= tolerance:
                break

    if abs(best_count - target_tokens) > tolerance:
        raise PromptConstructionError(
            f"prompt {prompt_id} reached {best_count} tokens; target {target_tokens} "
            f"with tolerance {tolerance}"
        )

    return PreparedPrompt(
        prompt_id=prompt_id,
        rendered=best_rendered,
        prompt_sha256=sha256_text(best_rendered),
        requested_input_tokens=target_tokens,
        actual_input_tokens=best_count,
    )
