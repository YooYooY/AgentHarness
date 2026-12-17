import json
from rich.console import Console
from rich.text import Text
from rich.markdown import Markdown

console = Console()


def read_input(prompt: str = "You > ") -> str:
    return console.input(Text(prompt, style="bold cyan"))


def print_markdown(content: str, title: str | None = None) -> None:
    if title:
        console.print(Text(title, style="bold green"))
    console.print(Markdown(content))
    console.print()


def print_tool_call(name: str, args: dict) -> None:
    header = Text(f"Tool > {name}", style="bold yellow")
    console.print(header)
    console.print_json(json.dumps(args, ensure_ascii=False))


def print_status(message: str, style: str = "dim") -> None:
    console.print(Text(message, style=style))
