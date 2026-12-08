from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.workflows.graph import run_workflow

app = FastAPI(title="Multi-Agent Business Automation", version="1.0")
OUTPUT_DIR = Path("outputs")


class RunRequest(BaseModel):
    topic: str = "AI agents for business process automation"
    csv_path: str = "data/sample_sales.csv"
    recipient: str = "manager@example.com"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/run")
def run(req: RunRequest):
    if not Path(req.csv_path).exists():
        raise HTTPException(status_code=400, detail=f"CSV not found: {req.csv_path}")
    try:
        result = run_workflow(req.topic, req.csv_path, req.recipient)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)[:500])
    return {
        "status": "escalated" if not result.get("report_path") else "completed",
        "clean_ratio": result.get("clean_ratio"),
        "data_result": result.get("data_result"),
        "research": result.get("research", ""),
        "report": result.get("report", ""),
        "report_path": result.get("report_path", ""),
        "email": result.get("email", ""),
        "email_path": result.get("email_path", ""),
    }


@app.get("/outputs")
def list_outputs():
    OUTPUT_DIR.mkdir(exist_ok=True)
    files = sorted((f.name for f in OUTPUT_DIR.glob("*.txt")), reverse=True)
    return {"count": len(files), "files": files}


@app.get("/outputs/{filename}")
def read_output(filename: str):
    path = OUTPUT_DIR / Path(filename).name
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return {"filename": path.name, "content": path.read_text(encoding="utf-8")}
from fastapi.responses import RedirectResponse


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")
