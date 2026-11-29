from typing import TypedDict

import pymupdf

MAX_PDF_BYTES = 15 * 1024 * 1024


class ExtractedPage(TypedDict):
    source: str
    page: int
    text: str


def extract_pdf(filename: str, data: bytes) -> list[ExtractedPage]:
    """Extract text from each page of a PDF supplied as bytes."""
    if not data:
        raise ValueError("PDF data cannot be empty.")
    if len(data) > MAX_PDF_BYTES:
        raise ValueError("PDFs must be 15 MB or smaller.")
    if not data.startswith(b"%PDF"):
        raise ValueError("The uploaded file is not a valid PDF.")

    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported.")

            pages = [
                {
                    "source": filename,
                    "page": page_number,
                    "text": page.get_text(),
                }
                for page_number, page in enumerate(document, start=1)
            ]
    except pymupdf.FileDataError as exc:
        raise ValueError(f"{filename!r} is not a readable PDF.") from exc

    if not any(page["text"].strip() for page in pages):
        raise ValueError(
            "The PDF has no extractable text. Scanned PDFs need OCR before indexing."
        )

    return pages
