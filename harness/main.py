from agent import agent_loop
from cli import print_markdown, read_input


def main():
    history = []
    while True:
        try:
            query = read_input()
        except (EOFError, KeyboardInterrupt):
            break
        if query.strip().lower() in ("q", "exit", ""):
            break
        history.append({"role": "user", "content": query})
        agent_loop(history)
        final = history[-1]

        if final.get("role") == "assistant" and final.get("content"):
            print_markdown(final["content"], title="Agent")


if __name__ == "__main__":
    main()
