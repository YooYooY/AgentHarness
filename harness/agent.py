import json

from rich import print_json
from cli import print_tool_call
from config import DEFAULT_MAX_TOKENS, MODEL_ID
from llm import call_llm
from prompt import get_system_prompt
from tools.executor import execute_tool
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
                    "content": f"[LLM invocation failed: {exc}]",
                }
            )
            return

        choice = response.choices[0]
        assistant = choice.message
        messages.append(assistant_message_dict(assistant))

        tool_calls = getattr(assistant, "tool_calls", None) or []
        if not tool_calls:
            return

        for tool_call in tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments or "{}")
                if not isinstance(args, dict):
                    raise ValueError("Tool arguments must be a JSON object.")
            except json.JSONDecodeError as exc:
                output = f"Error: Invalid JSON arguments: {exc}"
            else:
                print_tool_call(name, args)
                output = execute_tool(name, args)

            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": output}
            )
