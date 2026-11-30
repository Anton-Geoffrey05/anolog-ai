from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["data"]["status"] == "running"

def test_health_endpoint():

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    result = response.json()

    assert result["success"] is True

    assert result["data"]["status"] == "healthy"


def test_invalid_endpoint():

    response = client.get("/invalid-endpoint")

    assert response.status_code == 404

    assert response.json()["success"] is False


def test_request_monitoring_header():

    response = client.get("/api/v1/health")

    assert "X-Process-Time-Ms" in response.headers