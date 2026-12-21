from fastapi.testclient import TestClient

from app.main import MAX_FILE_SIZE_BYTES, app

client = TestClient(app)
URL = "/documents/upload"


def upload(filename: str, content: bytes, content_type: str):
    return client.post(URL, files={"file": (filename, content, content_type)})


# ---- Positive tests: valid files are accepted ----

def test_upload_valid_txt():
    response = upload("notes.txt", b"hello world", "text/plain")
    assert response.status_code == 200
    assert response.json() == {
        "filename": "notes.txt",
        "content_type": "text/plain",
        "size": 11,
    }


def test_upload_valid_pdf():
    response = upload("report.pdf", b"%PDF-1.4\nbody", "application/pdf")
    assert response.status_code == 200
    assert response.json()["filename"] == "report.pdf"


def test_upload_file_exactly_at_size_limit_is_accepted():
    response = upload("max.txt", b"x" * MAX_FILE_SIZE_BYTES, "text/plain")
    assert response.status_code == 200


# ---- Negative tests: bad requests are rejected ----

def test_upload_rejects_unsupported_extension():
    response = upload("data.csv", b"a,b,c", "text/csv")
    assert response.status_code == 415


def test_upload_rejects_empty_file():
    response = upload("empty.txt", b"", "text/plain")
    assert response.status_code == 400


def test_upload_rejects_file_over_size_limit():
    response = upload("big.txt", b"x" * (MAX_FILE_SIZE_BYTES + 1), "text/plain")
    assert response.status_code == 413


def test_upload_rejects_fake_pdf():
    response = upload("fake.pdf", b"this is not a pdf", "application/pdf")
    assert response.status_code == 400


def test_upload_without_file_returns_422():
    response = client.post(URL)
    assert response.status_code == 422
