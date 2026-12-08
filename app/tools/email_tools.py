from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("outputs")


def _save(prefix: str, text: str) -> str:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"{prefix}_{datetime.now():%Y%m%d_%H%M%S}.txt"
    path.write_text(text, encoding="utf-8")
    return str(path)


def save_email_draft(to: str, subject: str, body: str) -> str:
    """Save an email draft to the outputs folder."""
    return _save("email", f"To: {to}\nSubject: {subject}\n\n{body}\n")


def save_report(title: str, content: str) -> str:
    """Save a report to the outputs folder."""
    return _save("report", f"{title}\n{'=' * len(title)}\n\n{content}\n")
