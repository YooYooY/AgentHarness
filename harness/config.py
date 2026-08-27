import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(override=True)

MODEL_ID = os.environ["MODEL_ID"]

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"], base_url=os.environ["OPENAI_BASE_URL"]
)

DEFAULT_MAX_TOKENS = 1500
MAX_AGENT_STEPS = 8
MAX_SUBAGENT_STEPS = 5
SUBAGENT_MAX_TOKENS = 1000


WORKDIR = Path.cwd()

TEXT_ENCODING = "utf-8"

SKILLS_DIR = WORKDIR / "skills"

MAX_BYTES = 10000

PERSIST_THRESHOLD = 3000

TOOL_RESULT_DIR = WORKDIR / ".task_outputs" / "tool_results"

MAX_TOOL_RESULT_CHARS = 1500

MAX_MESSAGE_LENGTH = 24

KEEP_RECENT = 8

CONTEXT_LIMIT = 30_000

# History Context Compact
TRANSCRIPTS_DIR = WORKDIR / ".transcripts"
HISTORY_SUMMARY_MAX_TOKENS = 600
HISTORY_SUMMARY_INPUT_CHARS = 24_000

# Memory
MEMORY_DIR = WORKDIR / ".memory"

MEMORY_DIR.mkdir(exist_ok=True)

MEMORY_INDEX = MEMORY_DIR / "MEMORY.md"

MEMORY_EXTRACT_MAX_TOKENS = 300

MEMORY_CONSOLIDATE_MAX_TOKENS = 600

CONSOLIDATE_THRESHOLD = 20


# TodoWrite
TODO_REMINDER_ROUNDS = 5

# Error Recovery
MAX_RETRIES = 2

MAX_RECOVERY_RETRIES = 0

ESCALATE_MAX_TOKENS = 2000

FALLBACK_MODEL_ID = os.environ["FALLBACK_MODEL_ID"]

BASE_DELAY_MS = 500

# dedine how many times consecutively the event occurs 529 befor switching to the backup model
MAX_CONSECUTIVE_529 = 3

CONTINUATION_PROMPT = """
Output token limit hit. Resume directly-
no apology, no recap. Pick up mid-thought.
"""

# Task System
TASKS_DIR = WORKDIR / ".tasks"
TASKS_DIR.mkdir(exist_ok=True)

DURABLE_PATH = WORKDIR / "./scheduled_tasks.json"
