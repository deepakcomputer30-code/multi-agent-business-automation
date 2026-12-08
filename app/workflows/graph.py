from typing import TypedDict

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
        f"Keep source URLs. Do not invent facts.\n\n{raw}"
    )
    return {"research": summary}


def report_node(state: State) -> State:
    report = _ask(
        "Write a concise business report with sections: Summary, Research Findings, "
        "Data Quality, Key Numbers, Recommendations.\n\n"
        f"RESEARCH:\n{state['research']}\n\nDATA CHECK RESULT:\n{state['data_result']}"
    )
    path = save_report(f"Report: {state['topic']}", report)
    return {"report": report, "report_path": path}


def email_node(state: State) -> State:
    body = _ask(
        f"Write a professional email under 150 words to {state['recipient']} summarizing this report "
        f"and next steps. Output only the email body.\n\n{state['report']}"
    )
    path = save_email_draft(state["recipient"], f"Report ready: {state['topic']}", body)
    return {"email": body, "email_path": path}


def escalate_node(state: State) -> State:
    body = _ask(
        f"Write a short professional email under 120 words to {state['recipient']} explaining that the "
        "data file has too many quality problems to produce a reliable report, and ask for a corrected file. "
        f"Output only the email body.\n\nDATA CHECK RESULT:\n{state['data_result']}"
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
