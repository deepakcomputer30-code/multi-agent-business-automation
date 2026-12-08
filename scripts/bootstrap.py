"""Phase 1 bootstrap: builds the whole project skeleton, venv and installs dependencies."""
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path.cwd()

FILES = {
    "requirements.txt": """crewai
langgraph
langchain-openai
langchain-core
openai
fastapi
uvicorn
python-dotenv
pandas
pydantic
duckduckgo-search
requests
pytest
""",
    ".env": """OPENAI_API_KEY=your-openai-key-here
OPENAI_MODEL=gpt-4o-mini
N8N_WEBHOOK_URL=
""",
    ".gitignore": """.venv/
__pycache__/
.env
outputs/*
!outputs/.gitkeep
""",
    "README.md": "# Multi-Agent Business Automation System\n\nAI agents that research, check data, prepare reports and draft emails.\n",
    "app/__init__.py": "",
    "app/config.py": '''import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")

def check_config():
    if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("your-"):
        raise RuntimeError("Set OPENAI_API_KEY in the .env file first.")
''',
    "app/tools/__init__.py": "",
    "app/agents/__init__.py": "",
    "app/workflows/__init__.py": "",
    "app/api/__init__.py": "",
    "tests/__init__.py": "",
    "outputs/.gitkeep": "",
    "data/sample_sales.csv": """date,region,product,units,revenue
2026-11-01,North,Laptop,12,14400
2026-11-02,South,Laptop,8,9600
2026-11-03,East,Phone,25,17500
2026-11-04,West,Phone,,
2026-11-05,North,Tablet,15,9000
2026-11-06,South,Tablet,15,9000
2026-11-06,South,Tablet,15,9000
2026-11-07,East,Laptop,-3,-3600
2026-11-08,West,Laptop,10,12000
""",
}


def write_files():
    for rel, content in FILES.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            print(f"created  {rel}")
        else:
            print(f"exists   {rel} (skipped)")


def make_venv():
    venv_dir = ROOT / ".venv"
    if not venv_dir.exists():
        print("creating virtual environment...")
        venv.create(venv_dir, with_pip=True)
    return venv_dir / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def vscode_settings(py: Path):
    settings = ROOT / ".vscode" / "settings.json"
    settings.parent.mkdir(exist_ok=True)
    settings.write_text(
        '{\n  "python.defaultInterpreterPath": "%s",\n  "python.terminal.activateEnvironment": true\n}\n'
        % str(py).replace("\\", "/"),
        encoding="utf-8",
    )
    print("created  .vscode/settings.json")


def install(py: Path):
    print("installing dependencies (2-4 minutes)...")
    subprocess.check_call([str(py), "-m", "pip", "install", "--upgrade", "pip", "-q"])
    subprocess.check_call([str(py), "-m", "pip", "install", "-r", "requirements.txt", "-q"])


def verify(py: Path):
    code = "import crewai, langgraph, fastapi, pandas, langchain_openai; print('All imports OK')"
    subprocess.check_call([str(py), "-c", code])


if __name__ == "__main__":
    if sys.version_info < (3, 10) or sys.version_info >= (3, 14):
        print("WARNING: CrewAI works best on Python 3.10-3.13. You have", sys.version.split()[0])
    write_files()
    py = make_venv()
    vscode_settings(py)
    install(py)
    verify(py)
    print("\nPhase 1 complete.")