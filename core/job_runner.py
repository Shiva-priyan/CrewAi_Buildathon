from agents.claim_crew import run_claim_crew
from core.chunking import chunk_documents
from core.document_loader import load_knowledge_base, load_pdf_segments
from core.vector_store import build_index
from services.job import Job


def run_job(job: Job) -> None:
    try:
        job.emit(0, "running", "Preparing policy documents")
        if job.pdf is None:
            documents = load_knowledge_base()
        else:
            documents = load_pdf_segments(*job.pdf)
        index = build_index(chunk_documents(documents))

        job.emit(0, "running", "Retrieving insurance policy information")
        run_claim_crew(index, job)
    except Exception as error:
        job.error = str(error) or type(error).__name__
        job.emit(job.active_agent, "failed", "This stage could not finish")
    finally:
        job.emit(-1, "done", "Workflow ended")
