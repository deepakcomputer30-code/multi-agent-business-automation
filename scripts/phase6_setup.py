"""Phase 6: creates the n8n workflow file, final check script and README."""
import json
from pathlib import Path

# ---------- 1. n8n workflow ----------
workflow = {
    "name": "Multi-Agent Business Automation",
    "nodes": [
        {
            "parameters": {},
            "name": "Manual Trigger",
            "type": "n8n-nodes-base.manualTrigger",
            "typeVersion": 1,
            "position": [200, 300],
        },
        {
            "parameters": {
                "method": "POST",
                "url": "http://host.docker.internal:8000/run",
                "sendBody": True,
                "specifyBody": "json",
                "jsonBody": '{"topic": "AI agents for business process automation", '
                            '"csv_path": "data/sample_sales.csv", "recipient": "manager@example.com"}',
                "options": {"timeout": 600000},
            },
            "name": "Run Agents",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [440, 300],
        },
        {
            "parameters": {
                "conditions": {
                    "options": {"caseSensitive": True, "typeValidation": "strict"},
                    "conditions": [
                        {
                            "leftValue": "={{ $json.status }}",
                            "rightValue": "completed",
                            "operator": {"type": "string", "operation": "equals"},
                        }
                    ],
                    "combinator": "and",
                }
            },
            "name": "Completed?",
            "type": "n8n-nodes-base.if",
            "typeVersion": 2.2,
            "position": [680, 300],
        },
        {
            "parameters": {
                "assignments": {
                    "assignments": [
                        {"id": "1", "name": "result", "value": "Report and email created", "type": "string"},
                        {"id": "2", "name": "report_path", "value": "={{ $json.report_path }}", "type": "string"},
                    ]
                }
            },
            "name": "Success",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.4,
            "position": [920, 200],
        },
        {
            "parameters": {
                "assignments": {
                    "assignments": [
                        {"id": "1", "name": "result", "value": "Data quality problem, escalation email created", "type": "string"},
                        {"id": "2", "name": "clean_ratio", "value": "={{ $json.clean_ratio }}", "type": "number"},
                    ]
                }
            },
            "name": "Escalated",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.4,
            "position": [920, 400],
        },
    ],
    "connections": {
        "Manual Trigger": {"main": [[{"node": "Run Agents", "type": "main", "index": 0}]]},
        "Run Agents": {"main": [[{"node": "Completed?", "type": "main", "index": 0}]]},
        "Completed?": {"main": [
            [{"node": "Success", "type": "main", "index": 0}],
            [{"node": "Escalated", "type": "main", "index": 0}],
        ]},
    },
    "settings": {"executionOrder": "v1"},
}
Path("n8n").mkdir(exist_ok=True)
Path("n8n/workflow.json").write_text(json.dumps(workflow, indent=2), encoding="utf-8")
print("written  n8n/workflow.json")

# ---------- 2. Final check ----------
FINAL_CHECK = [
    'import sys',
    'from pathlib import Path',
    'import requests',
    '',
    'results = []',
    '',
    'def check(name, ok, hint=""):',
    '    results.append(ok)',
    '    print(("OK      " if ok else "FAILED  ") + name + ("" if ok else "  -> " + hint))',
    '',
    'print("=== FINAL CHECK ===")',
    'print()',
    'for p in ["app/agents/crew.py", "app/workflows/graph.py", "app/api/main.py",',
    '          "app/tools/research.py", "app/tools/data_checker.py", "app/tools/email_tools.py",',
    '          "n8n/workflow.json", "README.md"]:',
    '    check("File: " + p, Path(p).exists(), "missing")',
    '',
    'try:',
    '    h = requests.get("http://127.0.0.1:8000/health", timeout=5)',
    '    check("API running", h.status_code == 200, "start it with run_api.py")',
    '    if h.status_code == 200:',
    '        print()',
    '        print("Running full workflow through the API (1-2 min)...")',
    '        r = requests.post("http://127.0.0.1:8000/run", json={}, timeout=600)',
    '        check("POST /run", r.status_code == 200, r.text[:200])',
    '        if r.status_code == 200:',
    '            d = r.json()',
    '            check("Report created", bool(d["report_path"]) and Path(d["report_path"]).exists())',
    '            check("Email created", bool(d["email_path"]) and Path(d["email_path"]).exists())',
    'except Exception:',
    '    check("API running", False, "start it in Terminal 1 with: .venv\\\\Scripts\\\\python run_api.py")',
    '',
    'print()',
    'print("=== RESULT ===")',
    'print("PROJECT COMPLETE." if all(results) else str(results.count(False)) + " check(s) failed.")',
]
Path("final_check.py").write_text("\n".join(FINAL_CHECK) + "\n", encoding="utf-8")
print("written  final_check.py")

# ---------- 3. README ----------
README = [
    "# Multi-Agent Business Automation System",
    "",
    "AI agents collaborate to research information, check data, write reports and draft emails.",
    "",
    "## Architecture",
    "",
    "    n8n / any client --> FastAPI (/run) --> LangGraph workflow",
    "                         check_data --(clean < 50%)--> escalation email",
    "                              |",
    "                         research --> write_report --> draft_email",
    "",
    "| Layer | Tech |",
    "|---|---|",
    "| Agents | CrewAI (Researcher, Data Analyst, Report Writer, Email Drafter) |",
    "| Workflow and routing | LangGraph |",
    "| LLM | Google Gemini (free tier), configurable in .env |",
    "| API | FastAPI |",
    "| Automation | n8n |",
    "",
    "## Setup",
    "",
    "1. Use Python 3.10-3.13 and create a venv: py -3.13 -m venv .venv",
    "2. Activate it, then run: pip install -r requirements.txt and pip install google-genai",
    "3. Set GEMINI_API_KEY and LLM_MODEL in the .env file",
    "",
    "## Run",
    "",
    "    python run_api.py",
    "",
    "Open http://127.0.0.1:8000/docs and call POST /run. Reports and emails are saved in outputs/.",
    "",
    "## Use with n8n",
    "",
    "Import n8n/workflow.json into n8n. If n8n runs in Docker, host.docker.internal:8000 reaches this API.",
    "If n8n runs directly on your PC, change the URL to http://127.0.0.1:8000/run.",
    "",
    "## Project structure",
    "",
    "    app/agents/      CrewAI agents and crew",
    "    app/workflows/   LangGraph workflow",
    "    app/tools/       web search, data checker, email and report savers",
    "    app/api/         FastAPI endpoints",
    "    data/            sample CSV files",
    "    outputs/         generated reports and emails",
]
Path("README.md").write_text("\n".join(README) + "\n", encoding="utf-8")
print("written  README.md")
print()
print("Done. Now start the API in Terminal 1, then run final_check.py in Terminal 2.")