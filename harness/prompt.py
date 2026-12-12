PROMPT_SECTIONS = {
    "identity": "You are a code Agent. Work directly and do not over-explain."
}


def get_system_prompt() -> str:
    return PROMPT_SECTIONS["identity"]
