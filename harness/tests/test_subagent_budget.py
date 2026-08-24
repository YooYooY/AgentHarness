import json
from types import SimpleNamespace
from unittest.mock import patch

from config import MAX_SUBAGENT_STEPS, SUBAGENT_MAX_TOKENS
from tools import executor
from usage import TokenTracker


class FakeToolMessage:
    """A model response that always asks the subagent to run one tool."""

    def __init__(self, index):
        self.tool_calls = [
            SimpleNamespace(
                id=f"subagent_call_{index}",
                function=SimpleNamespace(
                    name="glob",
                    arguments=json.dumps({"pattern": "*.py"}),
                ),
            )
        ]

    def model_dump(self, exclude_none=True):
        return {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": self.tool_calls[0].id,
                    "type": "function",
                    "function": {
                        "name": "glob",
                        "arguments": json.dumps({"pattern": "*.py"}),
                    },
                }
            ],
        }


def test_subagent_uses_budget_and_forwards_tracker():
    """The subagent must share the parent tracker and stop after its own budget."""
    requests = []
    tool_trackers = []
    tracker = TokenTracker()

    def fake_create(**kwargs):
        requests.append(kwargs)
        index = len(requests)
        return SimpleNamespace(
            usage=SimpleNamespace(
                prompt_tokens=10,
                completion_tokens=2,
                total_tokens=12,
            ),
            choices=[
                SimpleNamespace(
                    message=FakeToolMessage(index),
                )
            ],
        )

    def fake_execute_tool(name, args, tracker=None):
        tool_trackers.append(tracker)
        return "mocked tool output"

    with (
        patch.object(executor.client.chat.completions, "create", side_effect=fake_create),
        patch("tools.executor.execute_tool", side_effect=fake_execute_tool),
    ):
        executor.run_spawn_subagent("test subagent", tracker=tracker)

    assert len(requests) == MAX_SUBAGENT_STEPS
    assert all(request["max_tokens"] == SUBAGENT_MAX_TOKENS for request in requests)
    assert tool_trackers == [tracker] * MAX_SUBAGENT_STEPS
    assert tracker.request_count == MAX_SUBAGENT_STEPS
    assert tracker.total_tokens == 12 * MAX_SUBAGENT_STEPS
