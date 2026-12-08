import os
from dotenv import load_dotenv

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")


def check_config():
    if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("your"):
        raise RuntimeError("Set GEMINI_API_KEY in the .env file first.")
