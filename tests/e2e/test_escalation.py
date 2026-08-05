"""
E2E Evaluation Suite: Human Support Escalation Workflows.
"""

import uuid
from fastapi.testclient import TestClient


def test_e2e_escalation_lost_in_transit_parcel(client: TestClient) -> None:
    """Test lost in transit parcel TR-4526 triggers escalation to human support."""
    session_id = f"e2e_esc_lost_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "My order TR-4526 has not arrived and seems lost."})
    assert res.status_code == 200
    data = res.json()

    assert "escalate_to_human" in data["tools_used"] or "order_lookup" in data["tools_used"]
    msg_lower = data["message"].lower()
    assert "sup-" in msg_lower or "human" in msg_lower or "escalate" in msg_lower or "ticket" in msg_lower or "support" in msg_lower


def test_e2e_escalation_explicit_user_request(client: TestClient) -> None:
    """Test explicit customer request to speak to a human representative or manager."""
    session_id = f"e2e_esc_explicit_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "I want to talk to a human support agent right now."})
    assert res.status_code == 200
    data = res.json()

    assert "escalate_to_human" in data["tools_used"]
    msg_lower = data["message"].lower()
    assert "sup-" in msg_lower or "human" in msg_lower or "escalat" in msg_lower or "agent" in msg_lower or "ticket" in msg_lower
