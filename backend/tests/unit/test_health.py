"""Tests for system health endpoints."""

from fastapi.testclient import TestClient

from app.main import app


def test_root_endpoint():
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["application"] == "Draftly"
    assert data["status"] == "running"


def test_health_endpoint():
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "Draftly"


def test_health_response_structure():
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert set(response.json().keys()) == {
        "status",
        "application",
    }
