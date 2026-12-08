import os

from crewai import Agent, Crew, Process, Task, LLM

from app.config import GEMINI_API_KEY, LLM_MODEL, check_config
from app.tools.crew_tools import (
    data_checker_tool,
    save_email_tool,
    save_report_tool,
    web_search_tool,
)


def build_llm() -> LLM:
    check_config()
    os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY
    return LLM(model=LLM_MODEL, temperature=0.3)

def run_crew(topic: str, csv_path: str = "data/sample_sales.csv", recipient: str = "manager@example.com") -> dict:
    """Run all four agents in sequence and return their outputs."""
    llm = build_llm()

    researcher = Agent(
        role="Business Researcher",
        goal="Find accurate, current information about the given topic.",
        backstory="You are a careful analyst who gathers facts from the web and never invents data.",
        tools=[web_search_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )
    analyst = Agent(
        role="Data Analyst",
        goal="Check the data for quality problems and summarize the clean numbers.",
        backstory="You validate business data, point out issues clearly, and report only what the data shows.",
        tools=[data_checker_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )
    writer = Agent(
        role="Report Writer",
        goal="Write a clear, concise business report from research and data findings.",
        backstory="You turn raw findings into short, well-structured reports for busy managers.",
        tools=[save_report_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )
    emailer = Agent(
        role="Email Drafter",
        goal="Draft a professional email that summarizes the report and its next steps.",
        backstory="You write polite, brief business emails with a clear call to action.",
        tools=[save_email_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    research_task = Task(
        description=(
            f"Research this topic: {topic}. Use the Web Search tool. "
            "Return 4-6 key findings as short bullet points, each with its source URL."
        ),
        expected_output="4-6 bullet points of findings with source URLs.",
        agent=researcher,
    )
    data_task = Task(
        description=(
            f"Use the Data Checker tool on the file '{csv_path}'. "
            "Report the data quality issues found and the key numbers from the clean data."
        ),
        expected_output="A short list of data issues and the clean totals.",
        agent=analyst,
    )
    report_task = Task(
        description=(
            "Write a business report with these sections: Summary, Research Findings, "
            "Data Quality, Key Numbers, Recommendations. Use the research and data results "
            "from the previous tasks. Then save it with the Save Report tool using a clear title."
        ),
        expected_output="The full report text, plus the file path where it was saved.",
        agent=writer,
        context=[research_task, data_task],
    )
    email_task = Task(
        description=(
            f"Draft an email to {recipient} summarizing the report in under 150 words. "
            "Save it with the Save Email Draft tool."
        ),
        expected_output="The email text, plus the file path where it was saved.",
        agent=emailer,
        context=[report_task],
    )

    crew = Crew(
        agents=[researcher, analyst, writer, emailer],
        tasks=[research_task, data_task, report_task, email_task],
        process=Process.sequential,
        verbose=False,
    )
    crew.kickoff()

    return {
        "research": research_task.output.raw if research_task.output else "",
        "data_analysis": data_task.output.raw if data_task.output else "",
        "report": report_task.output.raw if report_task.output else "",
        "email": email_task.output.raw if email_task.output else "",
    }
