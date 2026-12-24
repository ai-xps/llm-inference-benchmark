from queue import Queue

import pytest

from inference_bench.token_events import TokenEventQueue, flatten_token_ids


def test_flatten_accepts_nested_batch() -> None:
    assert flatten_token_ids([[7, 8]]) == [7, 8]


def test_skip_prompt_then_emit_tokens() -> None:
    events = TokenEventQueue(timeout_s=1.0, skip_prompt=True)
    events.put([1, 2, 3])
    events.put([10])
    events.put([11, 12])
    events.end()
    assert list(events) == [10, 11, 12]


def test_chunk_text_is_not_used_as_token_boundary() -> None:
    # Two tokens can decode to one text chunk; the queue still yields two ids.
    events = TokenEventQueue(timeout_s=1.0)
    events.put([99])  # prompt
    events.put(4)
    events.put(5)
    events.end()
    assert list(events) == [4, 5]


def test_timeout_when_generation_stalls() -> None:
    events = TokenEventQueue(timeout_s=0.05)
    with pytest.raises(TimeoutError, match="no token event"):
        next(iter(events))


def test_queue_is_independent_of_text_chunks() -> None:
    seen = Queue()
    events = TokenEventQueue(timeout_s=1.0)
    events.put([1])
    events.put([2])
    events.end()
    for token_id in events:
        seen.put(token_id)
    assert seen.qsize() == 1
