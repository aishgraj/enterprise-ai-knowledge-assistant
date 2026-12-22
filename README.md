# Enterprise AI Knowledge Assistant

A backend for an assistant that will answer questions over a document collection.

**Status:** Milestone 3. The API has a health check and a validated upload endpoint. Separately, a text extraction service can read text from PDF and UTF-8 TXT bytes. The extraction service is **not connected to the upload endpoint yet**, and uploaded files are still not stored. Chunking, embeddings, retrieval and the LLM layer are planned, not built. All data used in this project is public or synthetic.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open the interactive docs at http://127.0.0.1:8000/docs.

## Test

```bash
pytest -v
```

Currently 19 tests: 3 health, 8 upload, 8 text extraction.

## Endpoints

| Method | Path                | Purpose                                      |
|--------|---------------------|----------------------------------------------|
| GET    | /health             | Liveness check, returns JSON                 |
| POST   | /documents/upload   | Validate an uploaded file and report details |

### Upload validation rules

| Problem                                   | Status |
|-------------------------------------------|--------|
| No file sent                              | 422    |
| Extension is not .pdf or .txt             | 415    |
| File is empty                             | 400    |
| File is larger than 5 MB                  | 413    |
| .pdf file does not start with `%PDF-`     | 400    |

## Text extraction service

Code: `app/services/extraction.py`. It takes bytes and returns text, and knows nothing about HTTP.

- `extract_text_from_pdf(data)` uses `pypdf` and tidies whitespace.
- `extract_text_from_txt(data)` decodes UTF-8 (a leading byte order mark is ignored).

### Observed behaviour on test inputs

| Input                                        | Result                                   |
|----------------------------------------------|------------------------------------------|
| Normal text PDF                              | Text returned, trailing spaces removed   |
| Valid PDF with no text (like a scan)         | Empty string, no error                   |
| Starts with `%PDF-` but body is garbage      | `PdfStreamError`                         |
| Password-protected PDF                       | `FileNotDecryptedError`                  |
| UTF-8 text                                   | Decoded correctly                        |
| Bytes that are not valid UTF-8               | `UnicodeDecodeError`                     |

### Known limitations

- Scanned PDFs return empty text silently. OCR is not implemented.
- Errors from broken or encrypted PDFs are not yet turned into clean API responses.
- No limits on page count or parsing time. **Do not deploy this publicly** without security and resource controls.
- Uploaded files are not stored anywhere yet.
