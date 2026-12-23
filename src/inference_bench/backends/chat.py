"""Chat-template helpers shared by adapters."""

from __future__ import annotations

from typing import Any


def apply_chat_template(
    tokenizer: Any,
    messages: list[dict[str, str]],
    enable_thinking: bool,
) -> str:
    kwargs: dict[str, Any] = {
        "tokenize": False,
        "add_generation_prompt": True,
    }
    try:
        rendered = tokenizer.apply_chat_template(
            messages,
            enable_thinking=enable_thinking,
            **kwargs,
        )
    except TypeError:
        rendered = tokenizer.apply_chat_template(messages, **kwargs)
    if not isinstance(rendered, str):
        raise TypeError("chat template did not return text")
    return rendered


def directory_size_bytes(path: str) -> int | None:
    from pathlib import Path

    root = Path(path)
    if not root.exists():
        return None
    total = 0
    for item in root.rglob("*"):
        if item.is_file():
            total += item.stat().st_size
    return total
