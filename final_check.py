import sys
from pathlib import Path
import requests

results = []

def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else "  -> " + hint))

print("=== FINAL CHECK ===")
print()
for p in ["app/agents/crew.py", "app/workflows/graph.py", "app/api/main.py",
          "app/tools/research.py", "app/tools/data_checker.py", "app/tools/email_tools.py",
          "n8n/workflow.json", "README.md"]:
    check("File: " + p, Path(p).exists(), "missing")

try:
    h = requests.get("http://127.0.0.1:8000/health", timeout=5)
    check("API running", h.status_code == 200, "start it with run_api.py")
    if h.status_code == 200:
        print()
        print("Running full workflow through the API (1-2 min)...")
        r = requests.post("http://127.0.0.1:8000/run", json={}, timeout=600)
        check("POST /run", r.status_code == 200, r.text[:200])
        if r.status_code == 200:
            d = r.json()
            check("Report created", bool(d["report_path"]) and Path(d["report_path"]).exists())
            check("Email created", bool(d["email_path"]) and Path(d["email_path"]).exists())
except Exception:
    check("API running", False, "start it in Terminal 1 with: .venv\\Scripts\\python run_api.py")

print()
print("=== RESULT ===")
print("PROJECT COMPLETE." if all(results) else str(results.count(False)) + " check(s) failed.")
