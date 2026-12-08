# Multi-Agent Business Automation System

AI agents research a topic, check a CSV for data quality problems, write a report and draft an email.
If the data is too dirty (under 50% clean rows), the workflow escalates with an email instead of a report.

## Architecture

    Streamlit dashboard / FastAPI / n8n --> LangGraph workflow
                 check_data --(clean < 50%)--> escalation email
                      |
                 research --> write_report --> draft_email

## Tech stack

- CrewAI: agents and tools
- LangGraph: workflow and routing
- Google Gemini (free tier): LLM
- FastAPI: REST API
- Streamlit: dashboard
- n8n: automation (workflow in n8n/workflow.json)

## Run locally

1. Use Python 3.10-3.13 and create a venv: py -3.13 -m venv .venv
2. pip install -r requirements.txt
3. Copy .env.example to .env and add your GEMINI_API_KEY
4. Dashboard: python -m streamlit run app/dashboard.py
5. API: python run_api.py, then open http://127.0.0.1:8000/docs

## Deploy on Streamlit Community Cloud

Main file: app/dashboard.py. Add GEMINI_API_KEY and LLM_MODEL in the app Secrets settings
(see .streamlit/secrets.toml.example). Never commit your real keys.

## Project structure

    app/agents/      CrewAI agents and crew
    app/workflows/   LangGraph workflow
    app/tools/       web search, data checker, email and report savers
    app/api/         FastAPI endpoints
    app/dashboard.py Streamlit dashboard
    data/            sample CSV files
    scripts/         one-off setup scripts used while building
