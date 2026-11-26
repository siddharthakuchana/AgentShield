"""Unit tests for the agents API endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_agents():
    """Verify GET /api/v1/agents/ returns 200 OK and a list."""
    response = client.get("/api/v1/agents/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
