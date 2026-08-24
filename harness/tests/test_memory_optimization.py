from types import SimpleNamespace
from unittest.mock import patch

import agent
from memory import should_extract_memories
from usage import TokenTracker


class FakeToolMessage:
    """A response that forces the main agent to continue its tool loop."""

    def __init__(self, index):
        self.tool_calls = [
            SimpleNamespace(
                id=f"tool_call_{index}",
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


class FakeFinalMessage:
    tool_calls = []

    def model_dump(self, exclude_none=True):
        return {"role": "assistant", "content": "done"}


def test_memory_is_loaded_once_per_agent_run():
    """Memory selection belongs to run setup, not every tool-loop iteration."""
    calls = 0

    def fake_call_llm(*args, **kwargs):
        nonlocal calls
        calls += 1
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="tool_calls",
                    message=FakeToolMessage(calls),
                )
            ]
        )

    with (
        patch("agent.load_memories", return_value="") as load_memories,
        patch("agent.call_llm", side_effect=fake_call_llm),
        patch("agent.execute_tool", return_value="mocked tool output"),
    ):
        agent.agent_loop(
            [{"role": "user", "content": "inspect the project"}], TokenTracker()
        )

    assert calls == agent.MAX_AGENT_STEPS
    assert load_memories.call_count == 1


def test_memory_extraction_requires_an_explicit_prefix():
    assert not should_extract_memories(
        [{"role": "user", "content": "Please inspect this project."}]
    )
    assert should_extract_memories(
        [{"role": "user", "content": "记住：以后使用中文回答"}]
    )
    assert should_extract_memories(
        [{"role": "user", "content": "remember: prefer concise answers"}]
    )


def test_normal_user_message_does_not_extract_memory():
    """Finishing an ordinary task must not create an extra memory-model call."""
    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="stop",
                message=FakeFinalMessage(),
            )
        ]
    )

    with (
        patch("agent.load_memories", return_value=""),
        patch("agent.call_llm", return_value=response),
        patch("agent.extract_memories") as extract_memories,
        patch("agent.consolidate_memories"),
    ):
        agent.agent_loop(
            [{"role": "user", "content": "Summarize the project."}], TokenTracker()
        )

    extract_memories.assert_not_called()


def test_remember_message_extracts_memory_once():
    """The explicit command keeps memory extraction available when it is wanted."""
    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="stop",
                message=FakeFinalMessage(),
            )
        ]
    )

    with (
        patch("agent.load_memories", return_value=""),
        patch("agent.call_llm", return_value=response),
        patch("agent.extract_memories") as extract_memories,
        patch("agent.consolidate_memories"),
    ):
        agent.agent_loop(
            [{"role": "user", "content": "记住：以后使用中文回答"}], TokenTracker()
        )

    extract_memories.assert_called_once()
