"""
Integration / REST API tests for Chat Session endpoints.
"""

from fastapi.testclient import TestClient
from app.services.session_manager import session_manager


def test_get_session_history_not_found(client: TestClient):
    """Test GET history for non-existent session returns 400 Validation Error."""
    response = client.get("/api/v1/chat/history/non_existent_session_999")
    assert response.status_code == 400
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_get_session_history_success(client: TestClient):
    """Test GET history for existing session."""
    sid = "api_test_session_001"
    session_manager.create_session(sid)
    session_manager.add_message(sid, "user", "Where is my order TR-4521?")

    response = client.get(f"/api/v1/chat/history/{sid}")
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == sid
    assert data["current_order_id"] == "TR-4521"
    assert len(data["messages"]) == 1
    assert data["messages"][0]["content"] == "Where is my order TR-4521?"


def test_delete_session_success(client: TestClient):
    """Test DELETE session endpoint."""
    sid = "api_test_session_delete"
    session_manager.create_session(sid)

    response = client.delete(f"/api/v1/chat/session/{sid}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"

    # Confirm session is deleted
    assert session_manager.get_session(sid) is None
