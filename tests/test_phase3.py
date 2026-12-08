import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agents.crew import run_crew

print("=== PHASE 3 TEST ===")
print("Running 4 agents. This takes 1-3 minutes...\n")

before = set(Path("outputs").glob("*.txt"))
result = run_crew("AI agents for business process automation")
after = set(Path("outputs").glob("*.txt"))
new_files = sorted(after - before)

for name in ["research", "data_analysis", "report", "email"]:
    text = result.get(name, "")
    print(("OK      " if text.strip() else "FAILED  ") + f"{name} output ({len(text)} chars)")

print("\nNew files in outputs/:")
for f in new_files:
    print("  ", f)

print("\n--- EMAIL PREVIEW ---")
print(result.get("email", "")[:600])

ok = all(result.get(k, "").strip() for k in ["research", "data_analysis", "report", "email"])
print("\n=== RESULT ===")
print("PHASE 3 COMPLETE. Ready for Phase 4." if ok else "Some agents returned nothing. Paste the output here.")
