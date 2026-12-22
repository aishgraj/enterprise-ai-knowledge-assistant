"""Text extraction from uploaded documents.

This module knows nothing about HTTP or FastAPI: bytes go in, text comes out.
"""
import io

from pypdf import PdfReader


def _tidy(text: str) -> str:
    """Remove trailing spaces from each line and blank space at both ends."""
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def extract_text_from_pdf(data: bytes) -> str:
    """Return the text of every page in a PDF, given its raw bytes."""
    reader = PdfReader(io.BytesIO(data))
    pages = [page.extract_text() or "" for page in reader.pages]
    return _tidy("\n\n".join(pages))


def extract_text_from_txt(data: bytes) -> str:
    """Decode the bytes of a UTF-8 text file into a string.

    Raises UnicodeDecodeError if the bytes are not valid UTF-8.
    """
    return _tidy(data.decode("utf-8-sig"))
