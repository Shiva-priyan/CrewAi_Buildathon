from collections.abc import Callable

from crewai import Agent, LLM, Task, TaskOutput

from config import MODEL
from core.vector_store import VectorIndex
from tools.rag_tool import create_search_documents_tool


def create_policy_task(
    index: VectorIndex, callback: Callable[[TaskOutput], None]
) -> Task:
    policy_agent = Agent(
        role="Health Insurance Policy Researcher",
        goal=(
            "Answer the user's question using evidence from the uploaded "
            "health insurance policy."
        ),
        backstory=(
            "You carefully search policy wording, distinguish coverage from "
            "exclusions, and never invent terms that are absent from the source."
        ),
        tools=[create_search_documents_tool(index)],
        llm=LLM(model=MODEL, temperature=0),
        max_iter=5,
        allow_delegation=False,
        verbose=True,
    )

    return Task(
        description=(
            "Answer this insurance enquiry using the policy: {query}\n\n"
            "Use search_documents before answering. Search again with "
            "focused terms when the first passages do not cover the question. "
            "Base every coverage statement on retrieved text and cite its "
            "source filename and location. If the policy does not provide enough "
            "evidence, say that clearly instead of guessing."
        ),
        expected_output=(
            "A concise answer grounded in the uploaded policy, with source "
            "filename and location citations, or a clear statement that the policy "
            "does not contain enough evidence. State that the guidance is "
            "preliminary and is not a formal claim approval."
        ),
        agent=policy_agent,
        callback=callback,
    )
