"""Forces the project to use gemini-3.5-flash-lite, confirms what the app loads, then runs the Phase 3 test."""
import subprocess
import sys
from pathlib import Path

MODEL = "gemini/gemini-3.5-flash-lite"

# 1. Write the model into .env (replace any old LLM_MODEL line)
env = Path(".env")
lines = [l for l in env.read_text(encoding="utf-8").splitlines() if not l.startswith("LLM_MODEL=")]
lines.append(f"LLM_MODEL={MODEL}")
env.write_text("\n".join(lines) + "\n", encoding="utf-8")

# 2. Make config.py use the new default and let .env override old values
cfg = Path("app/config.py")
code = cfg.read_text(encoding="utf-8")
code = code.replace("load_dotenv()", "load_dotenv(override=True)")
code = code.replace("gemini/gemini-2.5-flash", MODEL)
cfg.write_text(code, encoding="utf-8")

# 3. Confirm what the app will actually use
check = subprocess.run([sys.executable, "-c",
                        "from app.config import LLM_MODEL; print('App will use:', LLM_MODEL)"],
                       capture_output=True, text=True)
print(check.stdout.strip() or check.stderr.strip())

# 4. Run the Phase 3 test
print("\nRunning Phase 3 test (1-3 minutes)...\n")
subprocess.run([sys.executable, "tests/test_phase3.py"])