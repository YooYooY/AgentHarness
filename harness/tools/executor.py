import inspect
from tools.handlers import TOOL_HANDLERS


def execute_tool(name: str, args: dict) -> str:
    handler = TOOL_HANDLERS.get(name)
    if not handler:
        return f"Error: Unknown tool {name}"

    sig = inspect.signature(handler)
    valid = {k: v for k, v in args.items() if k in sig.parameters}
    try:
        return handler(**valid)
    except Exception as exc:
        return f"Error: Tool '{name}' failed: {exc}"
