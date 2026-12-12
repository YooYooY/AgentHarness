from config import DEFAULT_MAX_TOKENS, MODEL_ID
from llm import call_llm
from prompt import get_system_prompt
from utils import assistant_message_dict

MAX_ITERATIONS = 10


def agent_loop(messages: list, max_iterations: int = MAX_ITERATIONS):
    max_tokens = DEFAULT_MAX_TOKENS
    model = MODEL_ID
    system = get_system_prompt()

    for _ in range(max_iterations):
        try:
            response = call_llm(system, messages, max_tokens, model)
        except Exception as exc:
            messages.append(
                {
                    "role": "assistant",
                    "content": f"[LLM 调用失败: {exc}]",
                }
            )
            return

        choice = response.choices[0]
        assistant = choice.message
        messages.append(assistant_message_dict(assistant))

        tool_calls = getattr(assistant, "tool_calls", None) or []
        if not tool_calls:
            return
