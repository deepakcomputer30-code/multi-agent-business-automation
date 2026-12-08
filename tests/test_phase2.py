import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.tools.data_checker import check_data
from app.tools.email_tools import save_email_draft, save_report
from app.tools.research import web_search

results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 2 CHECK ===\n")

# 1. Data checker (expects the 4 planted problems in sample_sales.csv)
r = check_data("data/sample_sales.csv")
check("Data checker runs", "error" not in r, str(r))
check("Finds duplicate row", any("duplicate" in i for i in r.get("issues", [])), "duplicates not detected")
check("Finds missing values", any("Missing" in i for i in r.get("issues", [])), "missing not detected")
check("Finds negative values", any("Negative" in i for i in r.get("issues", [])), "negatives not detected")
print("        clean rows:", r.get("rows_clean"), "of", r.get("rows_total"))

# 2. Save tools
p1 = save_email_draft("test@example.com", "Test subject", "Hello, this is a test.")
check("Email draft saved", Path(p1).exists(), p1)
p2 = save_report("Test Report", "Some content.")
check("Report saved", Path(p2).exists(), p2)

# 3. Web search (needs internet; a failure here is not fatal)
s = web_search("AI agents for business automation", 3)
check("Web search works", not s.startswith("Search failed") and not s.startswith("No results"), s[:120])

# 4. CrewAI wrappers load
try:
    from app.tools.crew_tools import data_checker_tool, save_email_tool, save_report_tool, web_search_tool
    check("CrewAI tool wrappers load", True)
except Exception as e:
    check("CrewAI tool wrappers load", False, str(e).splitlines()[0])

print("\n=== RESULT ===")
if all(results):
    print("PHASE 2 COMPLETE. Ready for Phase 3.")
else:
    print(f"{results.count(False)} check(s) failed. Fix the FAILED lines above.")
