import io
from pathlib import Path

import pytest
from pypdf import PdfWriter
from pypdf.errors import FileNotDecryptedError, PdfStreamError

from app.services.extraction import extract_text_from_pdf, extract_text_from_txt

SAMPLES = Path(__file__).parent / "samples"


def make_blank_pdf(password: str | None = None) -> bytes:
    """Build a one-page PDF with no text, optionally password-protected."""
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    if password:
        writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


# ---- PDF ----

def test_pdf_extracts_text_from_sample():
    data = (SAMPLES / "hello.pdf").read_bytes()
    assert extract_text_from_pdf(data) == (
        "Hello from page one.\nThis is a synthetic test document."
    )


def test_pdf_with_no_text_returns_empty_string():
    # Like a scanned document: valid PDF, nothing to extract.
    assert extract_text_from_pdf(make_blank_pdf()) == ""


def test_pdf_with_valid_signature_but_broken_body_raises():
    with pytest.raises(PdfStreamError):
        extract_text_from_pdf(b"%PDF-1.4\nthis is not really a pdf\n")


def test_pdf_encrypted_raises():
    with pytest.raises(FileNotDecryptedError):
        extract_text_from_pdf(make_blank_pdf(password="secret"))


# ---- TXT ----

def test_txt_decodes_utf8_and_trims():
    assert extract_text_from_txt("café notes\n".encode("utf-8")) == "café notes"


def test_txt_ignores_byte_order_mark():
    assert extract_text_from_txt(b"\xef\xbb\xbfhello") == "hello"


def test_txt_empty_returns_empty_string():
    assert extract_text_from_txt(b"") == ""


def test_txt_invalid_utf8_raises():
    with pytest.raises(UnicodeDecodeError):
        extract_text_from_txt(b"\xff\xfebad")
