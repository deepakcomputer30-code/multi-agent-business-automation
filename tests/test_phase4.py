import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.workflows.graph import run_workflow

results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 4 TEST ===\n")

print("Route A: good data -> full report (takes 1-2 min)...")
a = run_workflow("AI agents for business process automation", "data/sample_sales.csv")
check(f"Clean ratio {a.get('clean_ratio')} -> normal route", a.get("clean_ratio", 0) >= 0.5)
check("Research produced", bool(a.get("research", "").strip()))
check("Report saved", bool(a.get("report_path")) and Path(a["report_path"]).exists())
check("Email saved", bool(a.get("email_path")) and Path(a["email_path"]).exists())

print("\nRoute B: dirty data -> escalation email (takes under 1 min)...")
b = run_workflow("AI agents for business process automation", "data/dirty_sales.csv")
check(f"Clean ratio {b.get('clean_ratio')} -> escalation route", b.get("clean_ratio", 1) < 0.5)
check("No report written", not b.get("report_path"))
check("Escalation email saved", bool(b.get("email_path")) and Path(b["email_path"]).exists())

print("\n--- ESCALATION EMAIL PREVIEW ---")
print(b.get("email", "")[:500])

print("\n=== RESULT ===")
print("PHASE 4 COMPLETE. Ready for Phase 5." if all(results)
      else f"{results.count(False)} check(s) failed. Paste the output here.")
