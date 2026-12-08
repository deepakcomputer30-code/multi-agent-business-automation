"""Finds a Gemini model that actually works for your key, saves it to .env, re-runs the Phase 3 test."""
import os
import subprocess
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY", "").strip()
if not key:
    sys.exit("GEMINI_API_KEY missing in .env")

BASE = "https://generativelanguage.googleapis.com/v1beta"
r = requests.get(f"{BASE}/models", params={"key": key, "pageSize": 200}, timeout=30)
r.raise_for_status()
names = [m["name"].replace("models/", "") for m in r.json().get("models", [])
         if "generateContent" in m.get("supportedGenerationMethods", [])]

skip = ("image", "tts", "live", "audio", "embedding", "robotics", "computer", "thinking", "exp")
cands = [n for n in names if "flash" in n and not any(s in n for s in skip)]
cands.sort(key=lambda n: (n != "gemini-3.5-flash-lite", "lite" not in n, n), reverse=False)
print("Candidates:", cands[:8], "\n")

chosen = None
for n in cands[:8]:
    resp = requests.post(f"{BASE}/models/{n}:generateContent", params={"key": key}, timeout=60,
                         json={"contents": [{"parts": [{"text": "Say OK"}]}]})
    print(f"{n}: HTTP {resp.status_code}")
    if resp.status_code == 200:
        chosen = n
        break

if not chosen:
    sys.exit("No model worked. Wait 1-2 minutes (rate limit) and run again, or paste this output.")

env = Path(".env")
lines = [l for l in env.read_text(encoding="utf-8").splitlines() if not l.startswith("LLM_MODEL=")]
lines.append(f"LLM_MODEL=gemini/{chosen}")
env.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nSaved LLM_MODEL=gemini/{chosen}\n")

subprocess.run([sys.executable, "tests/test_phase3.py"])