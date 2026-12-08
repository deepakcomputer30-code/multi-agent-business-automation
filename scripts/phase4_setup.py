"""Phase 4: creates the LangGraph workflow and tests both routes."""
import subprocess
import sys
from pathlib import Path

FILES = {
    "app/workflows/graph.py": '''from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.crew import build_llm
from app.tools.data_checker import check_data
from app.tools.email_tools import save_email_draft, save_report
from app.tools.research import web_search

CLEAN_THRESHOLD = 0.5  # below this share of clean rows, we escalate


class State(TypedDict, total=False):
    topic: str
    csv_path: str
    recipient: str
    data_result: dict
    clean_ratio: float
    research: str
    report: str
    report_path: str
    email: str
    email_path: str
    route: str


def _ask(prompt: str) -> str:
    return str(build_llm().call(prompt))


def check_data_node(state: State) -> State:
    result = check_data(state["csv_path"])
    if "error" in result:
        return {"data_result": result, "clean_ratio": 0.0}
    ratio = result["rows_clean"] / max(result["rows_total"], 1)
    return {"data_result": result, "clean_ratio": round(ratio, 2)}


def route_node(state: State) -> str:
    return "research" if state["clean_ratio"] >= CLEAN_THRESHOLD else "escalate_email"


def research_node(state: State) -> State:
    raw = web_search(state["topic"], 5)
    summary = _ask(
        f"Summarize these search results about '{state['topic']}' into 4-6 short bullet points. "
        f"Keep source URLs. Do not invent facts.\\n\\n{raw}"
    )
    return {"research": summary}


def report_node(state: State) -> State:
    report = _ask(
        "Write a concise business report with sections: Summary, Research Findings, "
        "Data Quality, Key Numbers, Recommendations.\\n\\n"
        f"RESEARCH:\\n{state['research']}\\n\\nDATA CHECK RESULT:\\n{state['data_result']}"
    )
    path = save_report(f"Report: {state['topic']}", report)
    return {"report": report, "report_path": path}


def email_node(state: State) -> State:
    body = _ask(
        f"Write a professional email under 150 words to {state['recipient']} summarizing this report "
        f"and next steps. Output only the email body.\\n\\n{state['report']}"
    )
    path = save_email_draft(state["recipient"], f"Report ready: {state['topic']}", body)
    return {"email": body, "email_path": path}


def escalate_node(state: State) -> State:
    body = _ask(
        f"Write a short professional email under 120 words to {state['recipient']} explaining that the "
        "data file has too many quality problems to produce a reliable report, and ask for a corrected file. "
        f"Output only the email body.\\n\\nDATA CHECK RESULT:\\n{state['data_result']}"
    )
    path = save_email_draft(state["recipient"], "Action needed: data quality problem", body)
    return {"email": body, "email_path": path, "report": "", "report_path": ""}


def build_graph():
    g = StateGraph(State)
    g.add_node("check_data", check_data_node)
    g.add_node("research", research_node)
    g.add_node("write_report", report_node)
    g.add_node("draft_email", email_node)
    g.add_node("escalate_email", escalate_node)

    g.add_edge(START, "check_data")
    g.add_conditional_edges("check_data", route_node,
                            {"research": "research", "escalate_email": "escalate_email"})
    g.add_edge("research", "write_report")
    g.add_edge("write_report", "draft_email")
    g.add_edge("draft_email", END)
    g.add_edge("escalate_email", END)
    return g.compile()


def run_workflow(topic: str, csv_path: str = "data/sample_sales.csv",
                 recipient: str = "manager@example.com") -> dict:
    return build_graph().invoke({"topic": topic, "csv_path": csv_path, "recipient": recipient})
''',
    "data/dirty_sales.csv": """date,region,product,units,revenue
2026-11-01,North,Laptop,,
2026-11-02,South,Laptop,-5,-6000
2026-11-03,East,Phone,,
2026-11-04,West,Phone,-2,-1400
2026-11-05,North,Tablet,15,9000
""",
    "tests/test_phase4.py": '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.workflows.graph import run_workflow

results = []


def check(name, ok, hint=""):
    results.append(ok)
    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else f"  -> {hint}"))


print("=== PHASE 4 TEST ===\\n")

print("Route A: good data -> full report (takes 1-2 min)...")
a = run_workflow("AI agents for business process automation", "data/sample_sales.csv")
check(f"Clean ratio {a.get('clean_ratio')} -> normal route", a.get("clean_ratio", 0) >= 0.5)
check("Research produced", bool(a.get("research", "").strip()))
check("Report saved", bool(a.get("report_path")) and Path(a["report_path"]).exists())
check("Email saved", bool(a.get("email_path")) and Path(a["email_path"]).exists())

print("\\nRoute B: dirty data -> escalation email (takes under 1 min)...")
b = run_workflow("AI agents for business process automation", "data/dirty_sales.csv")
check(f"Clean ratio {b.get('clean_ratio')} -> escalation route", b.get("clean_ratio", 1) < 0.5)
check("No report written", not b.get("report_path"))
check("Escalation email saved", bool(b.get("email_path")) and Path(b["email_path"]).exists())

print("\\n--- ESCALATION EMAIL PREVIEW ---")
print(b.get("email", "")[:500])

print("\\n=== RESULT ===")
print("PHASE 4 COMPLETE. Ready for Phase 5." if all(results)
      else f"{results.count(False)} check(s) failed. Paste the output here.")
''',
}

for rel, content in FILES.items():
    path = Path(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("written ", rel)

print("\nRunning test...\n")
subprocess.run([sys.executable, "tests/test_phase4.py"])