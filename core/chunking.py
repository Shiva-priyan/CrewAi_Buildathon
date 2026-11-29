from typing import TypedDict

from core.document_loader import DocumentSegment


class TextChunk(TypedDict):
    source: str
    loc: str
    text: str


def _chunk_end(text: str, start: int, limit: int) -> int:
    boundary_start = start + (limit - start) // 2
    for separator in ("\n\n", "\n", ". ", "; ", " "):
        boundary = text.rfind(separator, boundary_start, limit)
        if boundary >= boundary_start:
            return boundary + len(separator)
    return limit


def chunk_documents(
    documents: list[DocumentSegment],
    chunk_chars: int = 900,
    overlap_chars: int = 150,
) -> list[TextChunk]:
    if chunk_chars < 1:
        raise ValueError("chunk_chars must be at least 1.")
    if overlap_chars < 0 or overlap_chars >= chunk_chars:
        raise ValueError("overlap_chars must be between 0 and chunk_chars - 1.")

    chunks: list[TextChunk] = []
    for document in documents:
        text = document["text"].strip()
        start = 0

        while start < len(text):
            limit = min(start + chunk_chars, len(text))
            end = limit if limit == len(text) else _chunk_end(text, start, limit)
            content = text[start:end].strip()

            if content:
                chunks.append(
                    {
                        "source": document["source"],
                        "loc": document["loc"],
                        "text": content,
                    }
                )

            if end >= len(text):
                break
            start = max(start + 1, end - overlap_chars)

    if not chunks:
        raise ValueError("No extractable text was found in the selected documents.")

    return chunks
