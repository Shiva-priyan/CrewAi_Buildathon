import hashlib
from typing import Any

from crewai.tools import BaseTool, tool
import numpy as np
from openai import OpenAI

from config import EMBEDDING_MODEL, MIN_SCORE, TOP_K


def embed_texts(texts: list[str]) -> np.ndarray:

    client = OpenAI(
        timeout=60,
        max_retries=2
    )

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts
    )

    vectors = np.array(
        [item.embedding for item in response.data],
        dtype=np.float32
    )

    norms = np.linalg.norm(
        vectors,
        axis=1,
        keepdims=True
    )

    return vectors / (norms + 1e-12)


def retrieve(
    index: Any,
    question: str,
    top_k: int = TOP_K,
) -> list[dict[str, Any]]:

    question_vector = embed_texts(
        [question]
    )[0]

    scores = index.matrix @ question_vector

    order = np.argsort(-scores)[:top_k]

    return [
        {
            **index.chunks[i],
            "score": float(scores[i])
        }
        for i in order
    ]


def create_search_documents_tool(
    index: Any,
    top_k: int = TOP_K,
    min_score: float = MIN_SCORE,
) -> BaseTool:
    """Create the CrewAI policy-search tool bound to a document index."""
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")
    if not -1.0 <= min_score <= 1.0:
        raise ValueError("min_score must be between -1 and 1.")

    @tool("search_documents")
    def search_documents(question: str) -> str:
        """Find relevant health insurance policy passages for the question."""
        if not question.strip():
            raise ValueError("Search question cannot be empty.")

        hits = retrieve(index, question, top_k)
        relevant_hits = [
            hit for hit in hits if hit["score"] >= min_score
        ]
        if not relevant_hits:
            return (
                "No relevant policy information found. "
                "Do not invent policy conditions."
            )

        return "\n\n".join(
            f"Source: {hit['source']}\n"
            f"Location: {hit['loc']}\n"
            f"Score: {hit['score']:.3f}\n"
            f"Content: {hit['text']}"
            for hit in relevant_hits
        )

    return search_documents


def document_hash(content):

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()
