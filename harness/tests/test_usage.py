from types import SimpleNamespace

from usage import TokenTracker


def test_tracker_accumulates_usage_by_call_kind():
    """TokenTracker should use provider-reported usage, not estimate text length."""
    tracker = TokenTracker()
    main_response = SimpleNamespace(
        usage=SimpleNamespace(
            prompt_tokens=100,
            completion_tokens=20,
            total_tokens=120,
        )
    )
    memory_response = SimpleNamespace(
        usage=SimpleNamespace(
            prompt_tokens=30,
            completion_tokens=10,
            total_tokens=40,
        )
    )

    tracker.record(main_response, "main")
    tracker.record(memory_response, "memory_extract")

    assert tracker.request_count == 2
    assert tracker.prompt_tokens == 130
    assert tracker.completion_tokens == 30
    assert tracker.total_tokens == 160
    assert tracker.by_kind == {"main": 120, "memory_extract": 40}


def test_tracker_ignores_responses_without_usage():
    """A compatible API proxy may omit usage; tracking must not crash in that case."""
    tracker = TokenTracker()

    tracker.record(SimpleNamespace(usage=None), "main")

    assert tracker.request_count == 0
    assert tracker.total_tokens == 0
