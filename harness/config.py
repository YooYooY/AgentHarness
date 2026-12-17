import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

MODEL_ID = os.environ.get("MODEL_ID", "gpt-4o-mini")
DEFAULT_MAX_TOKENS = int(os.environ.get("DEFAULT_MAX_TOKENS", "8000"))
WORKDIR = Path.cwd().resolve()
TEXT_ENCODING = "utf-8"


api_key = os.environ.get("OPENAI_API_KEY")
base_url = os.environ.get("OPENAI_BASE_URL")

if not api_key:
    raise ValueError("Missing OPENAI_API_KEY. Please configure it in .env")

client = OpenAI(api_key=api_key, base_url=base_url)
