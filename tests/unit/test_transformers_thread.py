from threading import Thread

from inference_bench.token_events import TokenEventQueue


def test_generation_thread_error_unblocks_iterator() -> None:
    events = TokenEventQueue(timeout_s=1.0)
    errors: list[BaseException] = []

    def worker() -> None:
        try:
            raise RuntimeError("generate failed")
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)
            events.end()

    thread = Thread(target=worker)
    thread.start()
    collected = list(events)
    thread.join()
    assert collected == []
    assert isinstance(errors[0], RuntimeError)
