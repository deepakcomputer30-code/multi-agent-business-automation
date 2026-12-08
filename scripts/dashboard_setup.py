"""Installs Streamlit and creates the dashboard."""
import subprocess
import sys
from pathlib import Path

print("Installing streamlit (1-2 min)...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit", "-q"])

DASHBOARD = r'''import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.workflows.graph import run_workflow

OUTPUT_DIR = ROOT / "outputs"
DATA_DIR = ROOT / "data"

st.set_page_config(page_title="Multi-Agent Automation", page_icon="🤖", layout="wide")
st.title("🤖 Multi-Agent Business Automation")
st.caption("Agents research, check data, write a report and draft an email.")

if "result" not in st.session_state:
    st.session_state.result = None

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Inputs")
    topic = st.text_input("Research topic", "AI agents for business process automation")
    recipient = st.text_input("Email recipient", "manager@example.com")

    source = st.radio("Data source", ["Sample data", "Dirty sample (test escalation)", "Upload CSV"])
    csv_path = str(DATA_DIR / "sample_sales.csv")
    if source.startswith("Dirty"):
        csv_path = str(DATA_DIR / "dirty_sales.csv")
    elif source == "Upload CSV":
        up = st.file_uploader("CSV file", type="csv")
        if up is not None:
            target = DATA_DIR / "uploaded.csv"
            target.write_bytes(up.getvalue())
            csv_path = str(target)
            st.success("Uploaded: " + up.name)
        else:
            csv_path = ""

    run = st.button("Run agents", type="primary", use_container_width=True, disabled=not csv_path)
    st.caption("A run takes 1-2 minutes.")

if run:
    try:
        with st.spinner("Agents are working..."):
            st.session_state.result = run_workflow(topic, csv_path, recipient)
        st.session_state.error = None
    except Exception as e:
        st.session_state.result = None
        st.session_state.error = str(e)[:600]

if st.session_state.get("error"):
    st.error("Run failed: " + st.session_state.error)
    st.info("If this mentions 429 or quota, wait 2 minutes and try again (free-tier limit).")

res = st.session_state.result
tab_data, tab_research, tab_report, tab_email, tab_hist = st.tabs(
    ["📊 Data Quality", "🔎 Research", "📄 Report", "✉️ Email", "🗂️ History"]
)

with tab_data:
    if not res:
        st.info("Choose your inputs in the sidebar and click **Run agents**.")
    else:
        d = res["data_result"]
        if "error" in d:
            st.error(d["error"])
        else:
            ratio = res["clean_ratio"]
            c1, c2, c3 = st.columns(3)
            c1.metric("Total rows", d["rows_total"])
            c2.metric("Clean rows", d["rows_clean"])
            c3.metric("Clean ratio", f"{ratio:.0%}")
            if ratio >= 0.5:
                st.success("Data quality is acceptable: full report generated.")
            else:
                st.warning("Too many problems: an escalation email was written instead of a report.")
            st.subheader("Issues found")
            for issue in d["issues"]:
                st.write("- " + issue)
            by_region = d.get("clean_summary", {}).get("revenue_by_region")
            if by_region:
                st.subheader("Revenue by region (clean data)")
                st.bar_chart(pd.Series(by_region, name="revenue"))

with tab_research:
    if res and res.get("research"):
        st.markdown(res["research"])
    else:
        st.info("No research yet (it is skipped when data quality is too low).")

with tab_report:
    if res and res.get("report"):
        st.markdown(res["report"])
        st.download_button("Download report", res["report"], file_name="report.txt")
        st.caption("Saved at: " + res["report_path"])
    else:
        st.info("No report yet.")

with tab_email:
    if res and res.get("email"):
        st.text_area("Email draft", res["email"], height=260)
        st.download_button("Download email", res["email"], file_name="email.txt")
        st.caption("Saved at: " + res["email_path"])
    else:
        st.info("No email yet.")

with tab_hist:
    files = sorted(OUTPUT_DIR.glob("*.txt"), key=lambda f: f.stat().st_mtime, reverse=True)
    if not files:
        st.info("No saved files yet.")
    else:
        pick = st.selectbox("Saved files (newest first)", [f.name for f in files])
        st.text(( OUTPUT_DIR / pick).read_text(encoding="utf-8"))
'''

Path("app/dashboard.py").write_text(DASHBOARD, encoding="utf-8")
print("written  app/dashboard.py")

# Skip Streamlit's first-run email prompt and usage tracking
cfg = Path(".streamlit")
cfg.mkdir(exist_ok=True)
(cfg / "config.toml").write_text("[browser]\ngatherUsageStats = false\n", encoding="utf-8")
cred = Path.home() / ".streamlit" / "credentials.toml"
if not cred.exists():
    cred.parent.mkdir(exist_ok=True)
    cred.write_text('[general]\nemail = ""\n', encoding="utf-8")
print("written  .streamlit/config.toml")

# Syntax check
import py_compile
py_compile.compile("app/dashboard.py", doraise=True)
print("\nDashboard syntax OK.")
print("\nStart it with:\n  .venv\\Scripts\\python -m streamlit run app/dashboard.py")