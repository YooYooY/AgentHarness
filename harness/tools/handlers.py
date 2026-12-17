import os
from pathlib import Path
import subprocess
import glob as g

from config import TEXT_ENCODING, WORKDIR
from utils import decode_subprocess_output, safe_path

IGNORED_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache"}


def run_bash(command: str) -> str:
    dangerous = ["rm -rf", "sudo", "shutdown", "reboot", "> /dev/"]
    if any(d in command for d in dangerous):
        return "Error: Dangerous command blocked"
    try:
        result = subprocess.run(
            command, shell=True, cwd=WORKDIR, capture_output=True, timeout=120
        )
        out = decode_subprocess_output(
            (result.stdout or b"") + (result.stderr or b"")
        ).strip()
        return out[:50000] if out else "(empty output)"
    except subprocess.TimeoutExpired:
        return "Error: timeout(120 seconds)"
    except (FileNotFoundError, OSError) as e:
        return f"Error: {e}"


def run_read(path: str, limit: int | None = None) -> str:
    try:
        lines = safe_path(path).read_text(encoding=TEXT_ENCODING).splitlines()
        if limit is not None and limit > 0 and len(lines) > limit:
            lines = lines[:limit] + [f"...({len(lines)-limit} more lines)"]
        return "\n".join(lines)[:50000]
    except Exception as exc:
        return f"Error: {exc}"


def run_write(path: str, content: str) -> str:
    try:
        file_path = safe_path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding=TEXT_ENCODING)
        return f"Wrote {len(content)} characters to {path}"
    except Exception as exc:
        return f"Error: {exc}"


def run_edit(path: str, old_text: str, new_text: str) -> str:
    try:
        file_path = safe_path(path)
        text = file_path.read_text(encoding=TEXT_ENCODING)
        if old_text not in text:
            return f"Error: Target text not found in {path}"
        file_path.write_text(
            text.replace(old_text, new_text, 1), encoding=TEXT_ENCODING
        )
        return f"Edited {path}"
    except Exception as exc:
        return f"Error: {exc}"


def run_glob(pattern: str) -> str:
    try:
        results = []
        for match in sorted(g.glob(pattern, root_dir=WORKDIR, recursive=True)):
            if any(part in IGNORED_DIRS for part in Path(match).parts):
                continue
            if (WORKDIR / match).resolve().is_relative_to(WORKDIR):
                results.append(match)
        return "\n".join(results[:200]) if results else "(no matches)"
    except Exception as exc:
        return f"Error: {exc}"


TOOL_HANDLERS = {
    "bash": run_bash,
    "read_file": run_read,
    "write_file": run_write,
    "edit_file": run_edit,
    "glob": run_glob,
}
