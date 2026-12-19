from fastapi import FastAPI

SERVICE_NAME = "enterprise-ai-knowledge-assistant"

app = FastAPI(title="Enterprise AI Knowledge Assistant")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME}