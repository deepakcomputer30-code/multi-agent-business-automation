import sys
import importlib
from pathlib import Path

results = []

def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))

print("=== PHASE 1 CHECK ===\n")

# 1. Python version and venv
v = sys.version_info
check(f"Python version {v.major}.{v.minor}.{v.micro}", (3, 10) <= (v.major, v.minor) <= (3, 13),
      "CrewAI needs Python 3.10-3.13. Rebuild .venv with: py -3.13 -m venv .venv")
check("Running inside .venv", ".venv" in sys.executable.lower(),
      "Run with: .venv\\Scripts\\python check_phase1.py")

# 2. Files and folders
for p in [".env", "requirements.txt", "app/config.py", "app/tools", "app/agents",
          "app/workflows", "app/api", "tests", "outputs", "data/sample_sales.csv"]:
    check(f"Exists: {p}", Path(p).exists(), "Re-run bootstrap.py")

# 3. Libraries (each one checked separately)
for lib in ["crewai", "langgraph", "langchain_openai", "langchain_core", "openai",
            "fastapi", "uvicorn", "dotenv", "pandas", "pydantic",
            "duckduckgo_search", "requests", "pytest"]:
    try:
        importlib.import_module(lib)
        check(f"Library: {lib}", True)
    except Exception as e:
        check(f"Library: {lib}", False, str(e).splitlines()[0])

# 4. Config and API key
try:
    from app.config import OPENAI_API_KEY
    ok = bool(OPENAI_API_KEY) and not OPENAI_API_KEY.startswith("your-")
    check("OpenAI API key set in .env", ok, "Edit .env and paste your real key")
except Exception as e:
    check("app.config loads", False, str(e).splitlines()[0])

# 5. Sample data
try:
    import pandas as pd
    df = pd.read_csv("data/sample_sales.csv")
    check(f"Sample data readable ({len(df)} rows)", len(df) > 0, "Check data/sample_sales.csv")
except Exception as e:
    check("Sample data readable", False, str(e).splitlines()[0])

print("\n=== RESULT ===")
if all(results):
    print("PHASE 1 COMPLETE. Everything is OK. Ready for Phase 2.")
else:
    print(f"{results.count(False)} check(s) failed. Fix the FAILED lines above and run again.")