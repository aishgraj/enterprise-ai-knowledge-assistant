# Enterprise AI Knowledge Assistant

A backend for an assistant that will answer questions over a document collection.

**Status:** Milestone 2. The API has a health check and a validated document upload endpoint. Uploaded files are checked and then discarded: nothing is stored or processed yet. Text extraction, embeddings, retrieval and the LLM layer are planned, not built. All data used in this project is public or synthetic.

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

## Endpoints

| Method | Path                | Purpose                                      |
|--------|---------------------|----------------------------------------------|
| GET    | /health             | Liveness check, returns JSON                 |
| POST   | /documents/upload   | Validate an uploaded file and report details |

### Upload example

```bash
curl -F "file=@sample.txt" http://127.0.0.1:8000/documents/upload
```

Success returns `{"filename": "sample.txt", "content_type": "text/plain", "size": 35}`.

### Upload validation rules

| Problem                                   | Status |
|-------------------------------------------|--------|
| No file sent                              | 422    |
| Extension is not .pdf or .txt             | 415    |
| File is empty                             | 400    |
| File is larger than 5 MB                  | 413    |
| .pdf file does not start with `%PDF-`     | 400    |

### Known limitations

- The PDF check only looks at the first bytes. It does not prove the file is a complete, safe PDF.
- .txt files have no content check yet.
- Files are not saved anywhere yet.
