"""Switches the project from OpenAI to free Gemini, then re-runs the Phase 3 test."""
import os
import re
import subprocess
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY", "").strip()
if not key or key.startswith("your"):
    sys.exit("Add GEMINI_API_KEY=... to .env first, save it, then run this again.")

# 1. Ask Google which models this key can use, and pick a Flash model
r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                 params={"key": key, "pageSize": 200}, timeout=30)
if r.status_code != 200:
    sys.exit(f"Key rejected ({r.status_code}): {r.text[:200]}")

names = [m["name"].replace("models/", "") for m in r.json().get("models", [])
         if "generateContent" in m.get("supportedGenerationMethods", [])]
flash = [n for n in names if "flash" in n and "lite" not in n and "preview" not in n
         and "exp" not in n and "image" not in n and "tts" not in n and "live" not in n]
flash.sort(reverse=True)
if not flash:
    sys.exit("No Flash model found. Available: " + ", ".join(names[:15]))
model = "gemini/" + (next((n for n in flash if n == "gemini-2.5-flash"), flash[0]))
print("Using model:", model)

# 2. Save the model in .env
env = Path(".env")
lines = [l for l in env.read_text(encoding="utf-8").splitlines() if not l.startswith("LLM_MODEL=")]
lines.append(f"LLM_MODEL={model}")
env.write_text("\n".join(lines) + "\n", encoding="utf-8")

# 3. Rewrite config.py
Path("app/config.py").write_text('''import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini/gemini-2.5-flash")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")


def check_config():
    if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("your"):
        raise RuntimeError("Set GEMINI_API_KEY in the .env file first.")
''', encoding="utf-8")

# 4. Patch crew.py
p = Path("app/agents/crew.py")
code = p.read_text(encoding="utf-8")
code = code.replace("from app.config import OPENAI_API_KEY, OPENAI_MODEL, check_config",
                    "from app.config import GEMINI_API_KEY, LLM_MODEL, check_config")
code = re.sub(r"def build_llm\(\) -> LLM:.*?(?=\n\ndef run_crew)",
              'def build_llm() -> LLM:\n    check_config()\n    os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY\n'
              '    return LLM(model=LLM_MODEL, temperature=0.3)', code, flags=re.S)
p.write_text(code, encoding="utf-8")
print("Project switched to Gemini.\n")

# 5. Re-run the Phase 3 test
subprocess.run([sys.executable, "tests/test_phase3.py"])