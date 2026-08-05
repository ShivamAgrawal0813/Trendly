"""
E2E Evaluation Suite: Fault Tolerance & Failure Handling.
"""

import uuid
from fastapi.testclient import TestClient


def test_e2e_failure_invalid_payload(client: TestClient) -> None:
    """Test handling of missing/invalid chat request payload."""
    res = client.post("/api/v1/chat", json={})
    assert res.status_code == 422  # Pydantic validation error for missing session_id/message


def test_e2e_failure_empty_message(client: TestClient) -> None:
    """Test handling of empty user message string."""
    session_id = f"e2e_fail_empty_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": ""})
    assert res.status_code == 200
    data = res.json()
    assert "session_id" in data
    assert len(data["message"]) > 0
