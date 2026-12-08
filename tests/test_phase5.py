import sys
import time
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 5 TEST ===\n")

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

    print("\nCalling POST /run (1-2 min)...")
    r = requests.post(f"{BASE}/run", json={}, timeout=600)
    ok = r.status_code == 200
    check("POST /run works", ok, r.text[:300])
    if ok:
        d = r.json()
        check(f"Status: {d['status']}", d["status"] == "completed", "expected completed")
        check("Report file exists", Path(d["report_path"]).exists())
        check("Email file exists", Path(d["email_path"]).exists())

print("\n=== RESULT ===")
print("PHASE 5 COMPLETE. Ready for Phase 6." if all(results)
      else f"{results.count(False)} check(s) failed. Paste the output here.")
sys.exit(0)
