def assistant_message_dict(message) -> dict:
    data = message.model_dump(exclude_none=True)
    data["role"] = "assistant"
    return data


def decode_subprocess_output(data: bytes | None) -> str:
    if not data:
        return ""
    for encoding in ("utf-8", "gbk", "cp936"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")
