from base64 import b64encode
from html import escape

import streamlit as st

from config import ASSETS_DIR
from services.job import Job

AGENTS = (
    ("Policy Analyst", "policy.webp", "📋"),
    ("Regulatory Researcher", "research.webp", "🔎"),
    ("Documentation Agent", "record.webp", "🗂️"),
)
STATUS_LABELS = {
    "waiting": "Waiting",
    "running": "Processing...",
    "completed": "Completed",
    "warning": "Warning",
    "failed": "Failed",
}


def _avatar(name: str, filename: str, emoji: str) -> str:
    path = ASSETS_DIR / filename
    if path.is_file():
        data = b64encode(path.read_bytes()).decode("ascii")
        return (
            f'<img class="avatar" src="data:image/webp;base64,{data}" '
            f'alt="{escape(name)}">'
        )
    return f'<span class="avatar" aria-hidden="true">{emoji}</span>'


def render_workflow(job: Job | None) -> None:
    cards = []
    for index, (name, filename, emoji) in enumerate(AGENTS):
        state = (
            job.agents[index] if job is not None else {"status": "waiting", "message": ""}
        )
        status = state["status"]
        css_class = "active" if status == "running" else status
        message = f'<p>{escape(state["message"])}</p>' if state["message"] else ""
        cards.append(
            f'<div class="agent {css_class}">{_avatar(name, filename, emoji)}'
            f'<h3>{escape(name)}</h3>{message}'
            f'<span class="astatus">{STATUS_LABELS[status]}</span></div>'
        )
    st.html(f'<div class="agents" role="group" aria-label="Agent progress">{"".join(cards)}</div>')

    states = job.agents if job is not None else []
    finished_stages = sum(state["status"] in ("completed", "warning") for state in states)
    progress = round(finished_stages / len(AGENTS) * 100)
    st.progress(progress, text=f"{progress}% complete")

    finished = job is not None and not job.running
    if job is not None and finished and job.error:
        st.error(job.error)

    policy_answer = job.policy_answer if job is not None else ""
    web_answer = job.web_answer if job is not None else ""
    record = job.record if job is not None else None

    policy_tab, research_tab, record_tab = st.tabs(
        ["Policy Analysis", "Web Findings", "Enquiry Record"]
    )
    with policy_tab:
        if policy_answer:
            st.markdown(policy_answer)
        else:
            st.info(
                "No policy analysis is available." if finished else "Policy analysis pending."
            )
    with research_tab:
        if web_answer:
            st.markdown(web_answer)
        else:
            st.info("No web findings are available." if finished else "Web research pending.")
    with record_tab:
        if record is None:
            st.info("No enquiry record was produced." if finished else "Recording pending.")
        else:
            st.write(f"Enquiry ID: {record.enquiry_id or 'Unavailable'}")
            st.write(f"Local record: {record.local_status}")
            if record.sheets_status == "saved":
                st.success("Google Sheets updated.")
            else:
                st.warning("Google Sheets not verified.")
            for detail in record.details:
                st.warning(detail)
