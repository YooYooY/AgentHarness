import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

MODEL_ID = os.environ.get("MODEL_ID", "gpt-4o-mini")
DEFAULT_MAX_TOKENS = int(os.environ.get("DEFAULT_MAX_TOKENS", "8000"))

api_key = os.environ.get("OPENAI_API_KEY")
base_url = os.environ.get("OPENAI_BASE_URL")

if not api_key:
    raise ValueError(
        "OPENAI_API_KEY 环境变量未设置。请在 .env 文件中配置，或导出环境变量后再运行。"
    )

client = OpenAI(api_key=api_key, base_url=base_url)
