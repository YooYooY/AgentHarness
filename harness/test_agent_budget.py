from types import SimpleNamespace
from unittest.mock import patch

import agent
from config import MAX_AGENT_STEPS
from usage import TokenTracker


class FakeMessage:
    def __init__(self, index):
        self.tool_calls = [
            SimpleNamespace(
                id=f"call_{index}",
                function=SimpleNamespace(
                    name="glob",
                    arguments='{"pattern": "*.py"}',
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
                        "arguments": '{"pattern": "*.py"}',
                    },
                }
            ],
        }


def test_agent_stops_after_step_budget():
    calls = []

    def fake_call_llm(*args, **kwargs):
        calls.append((args, kwargs))
        message = FakeMessage(len(calls))
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="tool_calls",
                    message=message,
                )
            ]
        )

    messages = [{"role": "user", "content": "keep calling tools"}]

    with (
        patch("agent.call_llm", side_effect=fake_call_llm),
        patch("agent.execute_tool", return_value="mocked tool output"),
    ):
        agent.agent_loop(messages, TokenTracker())

    assert len(calls) == MAX_AGENT_STEPS
    assert messages[-1]["role"] == "assistant"
    assert "[Budget exhausted]" in messages[-1]["content"]
