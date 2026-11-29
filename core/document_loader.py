import re
from pathlib import Path
from typing import TypedDict

from config import KNOWLEDGE_DIR
from tools.document_tool import extract_pdf


class DocumentSegment(TypedDict):
    source: str
    loc: str
    text: str


def load_pdf_segments(filename: str, data: bytes) -> list[DocumentSegment]:
    return [
        {
            "source": page["source"],
            "loc": f"page {page['page']}",
            "text": page["text"],
        }
        for page in extract_pdf(filename, data)
        if page["text"].strip()
    ]


def _load_text_file(path: Path, source: str) -> list[DocumentSegment]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path.name!r} is not a UTF-8 text file.") from exc

    sections = [
        section.strip()
        for section in re.split(r"\n\s*\n", text)
        if section.strip()
    ]
    return [
        {
            "source": source,
            "loc": f"section {number}",
            "text": section,
        }
        for number, section in enumerate(sections, start=1)
    ]


def load_knowledge_base(
    directory: Path = KNOWLEDGE_DIR,
) -> list[DocumentSegment]:
    if not directory.is_dir():
        raise ValueError(
            f"Knowledge base folder not found: {directory}. "
            "Upload a policy PDF or add PDF/TXT files to that folder."
        )

    segments: list[DocumentSegment] = []
    files = sorted(
        path
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() in {".pdf", ".txt"}
    )

    for path in files:
        source = path.relative_to(directory).as_posix()
        if path.suffix.lower() == ".pdf":
            segments.extend(load_pdf_segments(source, path.read_bytes()))
        else:
            segments.extend(_load_text_file(path, source))

    if not segments:
        raise ValueError(
            f"No readable PDF or TXT documents found in {directory}."
        )

    return segments
