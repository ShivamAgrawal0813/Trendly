"""
E2E Evaluation Suite: Order Lookup & Ambiguity Conversations.
"""

import uuid
from fastapi.testclient import TestClient


def test_e2e_order_lookup_happy_path(client: TestClient) -> None:
    """Test happy path order status inquiry for TR-4521."""
    session_id = f"e2e_ord_happy_{uuid.uuid4().hex[:8]}"

    # Turn 1: Ask for order status with explicit Order ID
    res1 = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Where is my order TR-4521?"})
    assert res1.status_code == 200
    data1 = res1.json()

    assert data1["session_id"] == session_id
    assert "TR-4521" in data1["message"] or "in_transit" in data1["message"].lower() or "blue" in data1["message"].lower() or "july 31" in data1["message"].lower()
    assert "order_lookup" in data1["tools_used"]


def test_e2e_order_lookup_invalid_order_id(client: TestClient) -> None:
    """Test lookup for invalid/non-existent order ID TR-9999."""
    session_id = f"e2e_ord_invalid_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "What is the status of order TR-9999?"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    # Must indicate not found / invalid, zero hallucination
    assert "not found" in msg_lower or "invalid" in msg_lower or "couldn't find" in msg_lower or "no order" in msg_lower or "does not exist" in msg_lower
    assert "delivered on" not in msg_lower


def test_e2e_order_lookup_missing_order_id_prompt(client: TestClient) -> None:
    """Test prompt when user asks where package is without specifying Order ID."""
    session_id = f"e2e_ord_missing_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Where is my package?"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    # Assistant must prompt user for Order ID
    assert "order" in msg_lower or "id" in msg_lower or "number" in msg_lower or "provide" in msg_lower
