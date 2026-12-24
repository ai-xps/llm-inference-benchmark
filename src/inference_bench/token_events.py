"""Token-level generation events. Text chunks are not token boundaries."""

from __future__ import annotations

from queue import Empty, Queue
from typing import Any


def flatten_token_ids(value: Any) -> list[int]:
    """Normalise a streamer payload into a list of integer token ids."""
    if value is None:
        return []
    if hasattr(value, "tolist"):
        value = value.tolist()
    if isinstance(value, int):
        return [value]
    if not isinstance(value, (list, tuple)):
        raise TypeError(f"unsupported streamer payload: {type(value)!r}")
    if value and isinstance(value[0], (list, tuple)):
        if len(value) != 1:
            raise ValueError("token streamers in this benchmark support batch size 1")
        value = value[0]
    return [int(item) for item in value]


class TokenEventQueue:
    """Queue of generated token ids with a skip-prompt contract matching Transformers."""

    def __init__(self, *, timeout_s: float = 300.0, skip_prompt: bool = True) -> None:
        self.timeout_s = timeout_s
        self.skip_prompt = skip_prompt
        self.next_tokens_are_prompt = True
        self._queue: Queue[int | None] = Queue()

    def put(self, value: Any) -> None:
        token_ids = flatten_token_ids(value)
        if self.skip_prompt and self.next_tokens_are_prompt:
            self.next_tokens_are_prompt = False
            return
        for token_id in token_ids:
            self._queue.put(token_id)

    def end(self) -> None:
        self._queue.put(None)

    def __iter__(self):
        while True:
            try:
                item = self._queue.get(timeout=self.timeout_s)
            except Empty as exc:
                raise TimeoutError(
                    f"generation produced no token event within {self.timeout_s} seconds"
                ) from exc
            if item is None:
                return
            yield item
