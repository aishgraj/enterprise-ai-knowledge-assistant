# Enterprise AI Knowledge Assistant

A backend for an assistant that will answer questions over a document collection.

**Status:** Session 1. Only a FastAPI skeleton with a `GET /health` endpoint exists. Retrieval, embeddings and the LLM layer are planned, not built. All data used in this project is public or synthetic.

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

Then open http://127.0.0.1:8000/health, or the auto-generated docs at http://127.0.0.1:8000/docs.

## Test

```bash
pytest -v
```

## Endpoints

| Method | Path    | Purpose                      |
|--------|---------|------------------------------|
| GET    | /health | Liveness check, returns JSON |