"""
Deployment Smoke Test Suite.
Lightweight validation tests verifying live API endpoints and service deployment.
"""

import uuid
from fastapi.testclient import TestClient


def test_smoke_health_check(client: TestClient) -> None:
    """Smoke test GET /api/v1/health probe."""
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_smoke_tools_registry(client: TestClient) -> None:
    """Smoke test GET /api/v1/tools registry inspection."""
    res = client.get("/api/v1/tools")
    assert res.status_code == 200
    data = res.json()
    assert "tools" in data
    assert len(data["tools"]) >= 7


def test_smoke_chat_endpoint(client: TestClient) -> None:
    """Smoke test POST /api/v1/chat endpoint execution."""
    session_id = f"smoke_sess_{uuid.uuid4().hex[:8]}"
    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Where is my order TR-4521?"})
    assert res.status_code == 200
    data = res.json()
    assert data["session_id"] == session_id
    assert len(data["message"]) > 0
    assert "order_lookup" in data["tools_used"]


def test_smoke_policy_search(client: TestClient) -> None:
    """Smoke test POST /api/v1/policy/search endpoint."""
    res = client.post("/api/v1/policy/search", json={"query": "refund timeline"})
    assert res.status_code == 200
    data = res.json()
    assert "results" in data
