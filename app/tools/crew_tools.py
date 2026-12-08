"""CrewAI-ready wrappers around the plain tool functions (used in Phase 3)."""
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
