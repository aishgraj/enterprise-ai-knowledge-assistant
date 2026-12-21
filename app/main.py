from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile

SERVICE_NAME = "enterprise-ai-knowledge-assistant"
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
PDF_SIGNATURE = b"%PDF-"

app = FastAPI(title="Enterprise AI Knowledge Assistant")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME}


@app.post("/documents/upload")
async def upload_document(file: UploadFile):
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only .pdf and .txt files are allowed.",
        )

    # Read at most one byte more than the limit, so a huge file is never
    # loaded into memory in full.
    contents = await file.read(MAX_FILE_SIZE_BYTES + 1)

    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="File is too large. The maximum size is 5 MB.",
        )
    if extension == ".pdf" and not contents.startswith(PDF_SIGNATURE):
        raise HTTPException(
            status_code=400,
            detail="File content is not a valid PDF.",
        )

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(contents),
    }
