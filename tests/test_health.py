from fastapi.testclient import TestClient

from app.main import SERVICE_NAME, app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": SERVICE_NAME}


def test_health_rejects_post():
    assert client.post("/health").status_code == 405


def test_unknown_route_is_404():
    assert client.get("/nope").status_code == 404