def _fn_tool(
    name: str, description: str, properties: dict, required: list[str]
) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


TOOLS = [
    _fn_tool(
        "bash",
        "Execute a shell command in the workspace.",
        {"command": {"type": "string", "description": "Shell command to run."}},
        ["command"],
    ),
    _fn_tool(
        "read_file",
        "Read the contents of a text file inside the workspace.",
        {
            "path": {"type": "string", "description": "Relative path to the file."},
            "limit": {
                "type": "integer",
                "description": "Optional max number of lines to read.",
            },
        },
        ["path"],
    ),
    _fn_tool(
        "write_file",
        "Create or overwrite a file inside the workspace.",
        {
            "path": {"type": "string", "description": "Relative path to the file."},
            "content": {"type": "string", "description": "Full file content to write."},
        },
        ["path", "content"],
    ),
    _fn_tool(
        "edit_file",
        "Replace the first exact occurrence of old_text with new_text in a file.",
        {
            "path": {"type": "string", "description": "Relative path to the file."},
            "old_text": {"type": "string", "description": "Exact text to replace."},
            "new_text": {"type": "string", "description": "Replacement text."},
        },
        ["path", "old_text", "new_text"],
    ),
    _fn_tool(
        "glob",
        "Find files matching a glob pattern inside the workspace (supports **).",
        {
            "pattern": {
                "type": "string",
                "description": "Glob pattern such as '**/*.py'.",
            }
        },
        ["pattern"],
    ),
]
