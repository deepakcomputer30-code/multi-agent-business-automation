import os
from dotenv import load_dotenv

load_dotenv(override=True)


def _get(name, default=""):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default


OPENAI_API_KEY = _get("OPENAI_API_KEY")
OPENAI_MODEL = _get("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = _get("GEMINI_API_KEY")
LLM_MODEL = _get("LLM_MODEL", "gemini/gemini-3.5-flash-lite")
N8N_WEBHOOK_URL = _get("N8N_WEBHOOK_URL")


def check_config():
    if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("your"):
        raise RuntimeError("Set GEMINI_API_KEY in .env (local) or in Streamlit Secrets (cloud).")
