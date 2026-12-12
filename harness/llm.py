from config import client


def call_llm(system: str, messages: list, max_tokens: int, model: str):
    return client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, *messages],
        max_tokens=max_tokens,
    )
