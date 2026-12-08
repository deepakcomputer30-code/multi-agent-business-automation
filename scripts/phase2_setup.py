"""Phase 2: creates the tool files and tests them."""
import subprocess
import sys
from pathlib import Path

FILES = {
    "app/tools/research.py": '''from datetime import datetime


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web and return a short text summary of the top results."""
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
    except Exception as e:
        return f"Search failed: {e}"

    if not results:
        return "No results found."

    lines = [f"Search: {query} ({datetime.now():%Y-%m-%d})"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r.get('title', '')}\\n   {r.get('body', '')}\\n   {r.get('href', '')}")
    return "\\n".join(lines)
''',
    "app/tools/data_checker.py": '''import json
from pathlib import Path

import pandas as pd


def check_data(csv_path: str = "data/sample_sales.csv") -> dict:
    """Check a CSV for missing values, duplicates and negative numbers."""
    path = Path(csv_path)
    if not path.exists():
        return {"error": f"File not found: {csv_path}"}

    df = pd.read_csv(path)
    num_cols = list(df.select_dtypes(include="number").columns)

    missing = {c: int(n) for c, n in df.isna().sum().items() if n > 0}
    duplicates = int(df.duplicated().sum())
    negatives = {c: int((df[c] < 0).sum()) for c in num_cols if (df[c] < 0).any()}

    clean = df.drop_duplicates().dropna()
    if num_cols:
        clean = clean[(clean[num_cols] >= 0).all(axis=1)]

    issues = []
    if missing:
        issues.append(f"Missing values: {missing}")
    if duplicates:
        issues.append(f"{duplicates} duplicate row(s)")
    if negatives:
        issues.append(f"Negative values: {negatives}")

    summary = {}
    if {"revenue", "units"}.issubset(clean.columns):
        summary = {
            "total_revenue": float(clean["revenue"].sum()),
            "total_units": int(clean["units"].sum()),
        }
        if "region" in clean.columns:
            summary["revenue_by_region"] = {k: float(v) for k, v in clean.groupby("region")["revenue"].sum().items()}

    return {
        "rows_total": int(len(df)),
        "rows_clean": int(len(clean)),
        "issues": issues or ["No issues found"],
        "clean_summary": summary,
    }


def data_report(csv_path: str = "data/sample_sales.csv") -> str:
    return json.dumps(check_data(csv_path), indent=2)
''',
    "app/tools/email_tools.py": '''from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("outputs")


def _save(prefix: str, text: str) -> str:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"{prefix}_{datetime.now():%Y%m%d_%H%M%S}.txt"
    path.write_text(text, encoding="utf-8")
    return str(path)


def save_email_draft(to: str, subject: str, body: str) -> str:
    """Save an email draft to the outputs folder."""
    return _save("email", f"To: {to}\\nSubject: {subject}\\n\\n{body}\\n")


def save_report(title: str, content: str) -> str:
    """Save a report to the outputs folder."""
    return _save("report", f"{title}\\n{'=' * len(title)}\\n\\n{content}\\n")
''',
    "app/tools/crew_tools.py": '''"""CrewAI-ready wrappers around the plain tool functions (used in Phase 3)."""
from crewai.tools import tool

from app.tools.data_checker import data_report
from app.tools.email_tools import save_email_draft, save_report
from app.tools.research import web_search


@tool("Web Search")
def web_search_tool(query: str) -> str:
    """Search the web for current information about a topic."""
    return web_search(query)


@tool("Data Checker")
def data_checker_tool(csv_path: str) -> str:
    """Check a CSV file for missing values, duplicates and negatives, and return a summary."""
    return data_report(csv_path)


@tool("Save Email Draft")
def save_email_tool(to: str, subject: str, body: str) -> str:
    """Save an email draft to a file and return its path."""
    return save_email_draft(to, subject, body)


@tool("Save Report")
def save_report_tool(title: str, content: str) -> str:
    """Save a report to a file and return its path."""
    return save_report(title, content)
''',
    "tests/test_phase2.py": '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.tools.data_checker import check_data
from app.tools.email_tools import save_email_draft, save_report
from app.tools.research import web_search

results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 2 CHECK ===\\n")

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

print("\\n=== RESULT ===")
if all(results):
    print("PHASE 2 COMPLETE. Ready for Phase 3.")
else:
    print(f"{results.count(False)} check(s) failed. Fix the FAILED lines above.")
''',
}

for rel, content in FILES.items():
    path = Path(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("written ", rel)

print("\nRunning tests...\n")
subprocess.run([sys.executable, "tests/test_phase2.py"])