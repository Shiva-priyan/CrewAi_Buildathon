from crewai import Crew, Process, TaskOutput

from agents.documentation_agent import create_documentation_task
from agents.policy_agent import create_policy_task
from agents.research_agent import create_research_task
from core.vector_store import VectorIndex
from services.job import Job
from services.storage import SaveAnswersContext, SaveOutcome, create_save_answers_tool


def _answer_status(answer: str, warning_phrases: tuple[str, ...]) -> str:
    normalized_answer = answer.casefold()
    if any(phrase in normalized_answer for phrase in warning_phrases):
        return "warning"
    return "completed"


def run_claim_crew(index: VectorIndex, job: Job) -> None:
    save_context: SaveAnswersContext | None = None
    policy_status: str | None = None

    def after_policy(output: TaskOutput) -> None:
        nonlocal policy_status
        job.policy_answer = output.raw
        policy_status = _answer_status(
            output.raw,
            (
                "no relevant policy information",
                "not enough evidence",
                "not available in the policy",
            ),
        )
        policy_message = (
            "Policy analysis returned limited evidence"
            if policy_status == "warning"
            else "Policy analysis completed"
        )
        job.emit(0, policy_status, policy_message)
        job.emit(1, "running", "Starting regulatory research")

    def after_web(output: TaskOutput) -> None:
        nonlocal save_context
        if policy_status is None:
            raise RuntimeError("The policy task did not capture an answer.")

        job.web_answer = output.raw
        web_status = _answer_status(
            output.raw,
            (
                "web research was unavailable",
                "web_search_unavailable",
                "no official search results",
                "no results were found",
            ),
        )
        save_context = SaveAnswersContext(
            user_query=job.query,
            policy_answer=job.policy_answer,
            web_answer=job.web_answer,
            policy_status=policy_status,
            web_status=web_status,
        )
        web_message = (
            "Web research returned limited evidence"
            if web_status == "warning"
            else "Web research completed"
        )
        job.emit(1, web_status, web_message)
        job.emit(2, "running", "Preparing enquiry record")

    def save_captured_answers() -> SaveOutcome:
        if save_context is None:
            raise RuntimeError("Both task outputs must be captured before saving.")
        outcome = save_context.save()
        job.record = outcome
        return outcome

    policy_task = create_policy_task(index, after_policy)
    research_task = create_research_task(after_web)
    documentation_task = create_documentation_task(
        create_save_answers_tool(save_captured_answers),
        context=[policy_task, research_task],
    )
    crew = Crew(
        agents=[policy_task.agent, research_task.agent, documentation_task.agent],
        tasks=[policy_task, research_task, documentation_task],
        process=Process.sequential,
        verbose=True,
    )

    try:
        crew.kickoff(
            inputs={
                "query": job.query.strip(),
                "search_query": job.public_phrase.strip() or job.query.strip(),
            }
        )
    finally:
        if save_context is not None and job.record is None:
            save_captured_answers()

    if job.record is None:
        raise RuntimeError("The crew did not capture both task outputs.")

    outcome = job.record
    if outcome.local_status == outcome.sheets_status == "saved":
        job.emit(2, "completed", "Enquiry record saved and verified")
    elif "saved" in (outcome.local_status, outcome.sheets_status):
        job.emit(2, "warning", "Enquiry record verified in one destination")
    else:
        job.emit(2, "failed", "No save destination verified the enquiry record")
