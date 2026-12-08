"""Prepares the project for GitHub and Streamlit Cloud."""
import re
import shutil
import subprocess
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def write(path, lines):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written ", path)


# 1. .gitignore
write(".gitignore", [
    ".venv/", "__pycache__/", "*.pyc", ".pytest_cache/", ".vscode/",
    ".env", ".streamlit/secrets.toml",
    "outputs/*", "!outputs/.gitkeep",
    "data/uploaded.csv", "install_log.txt",
])
Path("outputs").mkdir(exist_ok=True)
Path("outputs/.gitkeep").touch()

# 2. requirements.txt pinned to the versions installed in your venv
pkgs = ["crewai", "langgraph", "google-genai", "fastapi", "uvicorn", "python-dotenv",
        "pandas", "pydantic", "duckduckgo-search", "requests", "streamlit"]
req = []
for p in pkgs:
    try:
        req.append(p + "==" + version(p))
    except PackageNotFoundError:
        req.append(p)
write("requirements.txt", req)

# 3. Example files (no real keys)
model = "gemini/gemini-3.5-flash-lite"
if Path(".env").exists():
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("LLM_MODEL="):
            model = line.split("=", 1)[1].strip()
write(".env.example", ["GEMINI_API_KEY=your-key-here", "LLM_MODEL=" + model, "N8N_WEBHOOK_URL="])
write(".streamlit/secrets.toml.example", ['GEMINI_API_KEY = "paste-your-key-here"', 'LLM_MODEL = "' + model + '"'])

# 4. Move one-off setup scripts out of the root
Path("scripts").mkdir(exist_ok=True)
old = ["bootstrap.py", "check_phase1.py", "fix_install.py", "fix_model.py", "set_model.py",
       "switch_to_gemini.py", "phase2_setup.py", "phase3_setup.py", "phase4_setup.py",
       "phase5_setup.py", "phase6_setup.py", "dashboard_setup.py"]
for name in old:
    if Path(name).exists():
        shutil.move(name, "scripts/" + name)
        print("moved   ", name, "-> scripts/")

# 5. README
write("README.md", [
    "# Multi-Agent Business Automation System",
    "",
    "AI agents research a topic, check a CSV for data quality problems, write a report and draft an email.",
    "If the data is too dirty (under 50% clean rows), the workflow escalates with an email instead of a report.",
    "",
    "## Architecture",
    "",
    "    Streamlit dashboard / FastAPI / n8n --> LangGraph workflow",
    "                 check_data --(clean < 50%)--> escalation email",
    "                      |",
    "                 research --> write_report --> draft_email",
    "",
    "## Tech stack",
    "",
    "- CrewAI: agents and tools",
    "- LangGraph: workflow and routing",
    "- Google Gemini (free tier): LLM",
    "- FastAPI: REST API",
    "- Streamlit: dashboard",
    "- n8n: automation (workflow in n8n/workflow.json)",
    "",
    "## Run locally",
    "",
    "1. Use Python 3.10-3.13 and create a venv: py -3.13 -m venv .venv",
    "2. pip install -r requirements.txt",
    "3. Copy .env.example to .env and add your GEMINI_API_KEY",
    "4. Dashboard: python -m streamlit run app/dashboard.py",
    "5. API: python run_api.py, then open http://127.0.0.1:8000/docs",
    "",
    "## Deploy on Streamlit Community Cloud",
    "",
    "Main file: app/dashboard.py. Add GEMINI_API_KEY and LLM_MODEL in the app Secrets settings",
    "(see .streamlit/secrets.toml.example). Never commit your real keys.",
    "",
    "## Project structure",
    "",
    "    app/agents/      CrewAI agents and crew",
    "    app/workflows/   LangGraph workflow",
    "    app/tools/       web search, data checker, email and report savers",
    "    app/api/         FastAPI endpoints",
    "    app/dashboard.py Streamlit dashboard",
    "    data/            sample CSV files",
    "    scripts/         one-off setup scripts used while building",
])

# 6. Safety scan for API keys
pattern = re.compile(r"AIza[0-9A-Za-z_\-]{30,}|sk-[A-Za-z0-9_\-]{20,}")
skip_dirs = {".venv", ".git", "__pycache__", "outputs"}
hits = []
for f in Path(".").rglob("*"):
    if not f.is_file() or f.name == ".env" or any(part in skip_dirs for part in f.parts):
        continue
    try:
        text = f.read_text(encoding="utf-8")
    except Exception:
        continue
    if pattern.search(text):
        hits.append(str(f))
if hits:
    print("\nSTOPPED: possible API key found in:", hits)
    print("Remove the key from those files, then run this script again.")
    raise SystemExit(1)
print("\nOK      no API keys found in project files")

# 7. Git init and first commit
if shutil.which("git") is None:
    print("\nGit is not installed. Install it from https://git-scm.com/download/win, restart VS Code, run this again.")
    raise SystemExit(1)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


if not Path(".git").exists():
    git("init")
git("branch", "-M", "main")
git("add", ".")
tracked = git("ls-files").stdout.splitlines()
if ".env" in tracked or any(t.startswith(".venv/") for t in tracked):
    print("STOPPED: .env or .venv is being tracked. Paste this output in chat.")
    raise SystemExit(1)
print("OK      .env and .venv are NOT tracked (" + str(len(tracked)) + " files will be uploaded)")

r = git("commit", "-m", "Multi-agent business automation system")
if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr):
    print("\nCommit failed:", (r.stderr or r.stdout).strip()[:300])
    print("If it asks who you are, run these two (use your own details), then run this script again:")
    print('  git config --global user.name "Your Name"')
    print('  git config --global user.email "you@example.com"')
    raise SystemExit(1)
print("OK      committed\n\nNow follow Step 2 in the chat to push to GitHub.")