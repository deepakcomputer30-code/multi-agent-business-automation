"""Phase 5: creates the FastAPI app, starts it, tests every endpoint, then stops it."""
import subprocess
import sys
import time
from pathlib import Path

FILES = {
    "app/api/main.py": '''from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.workflows.graph import run_workflow

app = FastAPI(title="Multi-Agent Business Automation", version="1.0")
OUTPUT_DIR = Path("outputs")


class RunRequest(BaseModel):
    topic: str = "AI agents for business process automation"
    csv_path: str = "data/sample_sales.csv"
    recipient: str = "manager@example.com"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/run")
def run(req: RunRequest):
    if not Path(req.csv_path).exists():
        raise HTTPException(status_code=400, detail=f"CSV not found: {req.csv_path}")
    try:
        result = run_workflow(req.topic, req.csv_path, req.recipient)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)[:500])
    return {
        "status": "escalated" if not result.get("report_path") else "completed",
        "clean_ratio": result.get("clean_ratio"),
        "data_result": result.get("data_result"),
        "research": result.get("research", ""),
        "report": result.get("report", ""),
        "report_path": result.get("report_path", ""),
        "email": result.get("email", ""),
        "email_path": result.get("email_path", ""),
    }


@app.get("/outputs")
def list_outputs():
    OUTPUT_DIR.mkdir(exist_ok=True)
    files = sorted((f.name for f in OUTPUT_DIR.glob("*.txt")), reverse=True)
    return {"count": len(files), "files": files}


@app.get("/outputs/{filename}")
def read_output(filename: str):
    path = OUTPUT_DIR / Path(filename).name
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return {"filename": path.name, "content": path.read_text(encoding="utf-8")}
''',
    "run_api.py": '''import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.api.main:app", host="127.0.0.1", port=8000, reload=False)
''',
    "tests/test_phase5.py": '''import sys
import time
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 5 TEST ===\\n")

# wait for server
up = False
for _ in range(30):
    try:
        if requests.get(f"{BASE}/health", timeout=2).status_code == 200:
            up = True
            break
    except Exception:
        time.sleep(1)
check("Server is up (/health)", up, "server did not start")

if up:
    r = requests.get(f"{BASE}/outputs", timeout=10)
    check("GET /outputs works", r.status_code == 200 and r.json()["count"] > 0, r.text[:150])

    r = requests.post(f"{BASE}/run", json={"csv_path": "data/missing.csv"}, timeout=30)
    check("Bad CSV path returns 400", r.status_code == 400, f"got {r.status_code}")

    print("\\nCalling POST /run (1-2 min)...")
    r = requests.post(f"{BASE}/run", json={}, timeout=600)
    ok = r.status_code == 200
    check("POST /run works", ok, r.text[:300])
    if ok:
        d = r.json()
        check(f"Status: {d['status']}", d["status"] == "completed", "expected completed")
        check("Report file exists", Path(d["report_path"]).exists())
        check("Email file exists", Path(d["email_path"]).exists())

print("\\n=== RESULT ===")
print("PHASE 5 COMPLETE. Ready for Phase 6." if all(results)
      else f"{results.count(False)} check(s) failed. Paste the output here.")
sys.exit(0)
''',
}

for rel, content in FILES.items():
    path = Path(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("written ", rel)

print("\\nStarting server and running tests...\\n")
server = subprocess.Popen([sys.executable, "run_api.py"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
try:
    subprocess.run([sys.executable, "tests/test_phase5.py"])
finally:
    server.terminate()
    time.sleep(1)
    err = server.stderr.read().decode(errors="ignore") if server.stderr else ""
    if "Error" in err or "Traceback" in err:
        print("\\n--- SERVER ERRORS ---")
        print(err[-1500:])
    print("\\nTest server stopped.")