from rich.console import Console
from rich.text import Text
from rich.markdown import Markdown

console = Console()


def read_input(prompt: str = "你 > ") -> str:
    return console.input(Text(prompt, style="bold cyan"))


def print_markdown(content: str, title: str | None = None) -> None:
    if title:
        console.print(Text(title, style="bold green"))
    console.print(Markdown(content))
    console.print()
