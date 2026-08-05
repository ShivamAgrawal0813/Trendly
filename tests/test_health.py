"""
Unit and Integration Tests for Root and Health Endpoints.
"""

from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient) -> None:
    """Test root GET / endpoint returns welcome message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Trendly AI Support Assistant API"}


def test_health_endpoint(client: TestClient) -> None:
    """Test health GET /api/v1/health endpoint returns 200 and healthy status."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
