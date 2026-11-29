from pathlib import Path
from threading import Thread

import streamlit as st

from config import OPENAI_API_KEY
from core.job_runner import run_job
from services.job import Job
from tools.document_tool import MAX_PDF_BYTES
from ui.workflow import render_workflow


st.set_page_config(
    page_title="ClaimAssist AI",
    page_icon="🛡️",
    layout="wide"
)
st.html(Path(__file__).with_name("ui") / "styles.css")

st.title("ClaimAssist AI")

st.caption(
    "Health Insurance Claim Assistant"
)
st.caption(
    "Preliminary policy guidance only; this is not a formal claim approval "
    "or legal or financial advice."
)

if not OPENAI_API_KEY:
    st.error("Set OPENAI_API_KEY in your .env file before analyzing a policy.")

left, right = st.columns([4, 1])

with left:
    user_query = st.text_area(
        "Enter your insurance claim question",
        placeholder=(
            "Is knee surgery covered under "
            "my health insurance policy?"
        ),
        height=100
    )
    search_query = st.text_input(
        "Public search topic (optional)",
        placeholder="Health insurance waiting period rules in India",
        help="Use general search terms and omit personal or policy details.",
    )

with right:
    uploaded_pdf = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        max_upload_size=MAX_PDF_BYTES // (1024 * 1024),
    )

job: Job | None = st.session_state.get("job")
if job is not None:
    job.drain()
running = job is not None and job.running

analyze = st.button(
    "Analyze My Claim",
    type="primary",
    disabled=not OPENAI_API_KEY or running,
)

if analyze and not running:
    if not user_query.strip():
        st.warning("Please enter your question.")
    elif uploaded_pdf is not None and uploaded_pdf.size > MAX_PDF_BYTES:
        st.error("PDFs must be 15 MB or smaller.")
    else:
        pdf = (
            (uploaded_pdf.name, uploaded_pdf.getvalue()) if uploaded_pdf is not None else None
        )
        job = Job(user_query, search_query, pdf)
        Thread(target=run_job, args=(job,), daemon=True).start()
        st.session_state.job = job
        st.rerun()


@st.fragment(run_every=0.7 if running else None)
def workflow() -> None:
    current_job: Job | None = st.session_state.get("job")
    if current_job is not None:
        was_running = current_job.running
        current_job.drain()
        if was_running and not current_job.running:
            st.rerun()
    render_workflow(current_job)


workflow()
