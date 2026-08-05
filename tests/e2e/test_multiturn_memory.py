"""
E2E Evaluation Suite: Multi-turn State & Conversation Memory.
"""

import uuid
from fastapi.testclient import TestClient


def test_e2e_multiturn_memory_order_retention(client: TestClient) -> None:
    """Test multi-turn context retention of Order ID across implicit user queries."""
    session_id = f"e2e_mem_retention_{uuid.uuid4().hex[:8]}"

    # Turn 1: Explicit Order ID query
    res1 = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Where is my order TR-4521?"})
    assert res1.status_code == 200
    assert "order_lookup" in res1.json()["tools_used"]

    # Turn 2: Implicit query referencing previous order ("it")
    res2 = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Can I return it?"})
    assert res2.status_code == 200
    data2 = res2.json()

    # Agent should evaluate return eligibility for TR-4521 without demanding order ID again
    assert "check_return_eligibility" in data2["tools_used"] or "policy_search" in data2["tools_used"] or "TR-4521" in data2["message"]


def test_e2e_multiturn_memory_context_switching(client: TestClient) -> None:
    """Test switching active Order ID context mid-conversation."""
    session_id = f"e2e_mem_switch_{uuid.uuid4().hex[:8]}"

    # Turn 1: Query for TR-4521
    res1 = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Check status of TR-4521"})
    assert res1.status_code == 200
    assert "TR-4521" in res1.json()["message"] or "order_lookup" in res1.json()["tools_used"]

    # Turn 2: Switch context to TR-4522
    res2 = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Actually, check order TR-4522 instead"})
    assert res2.status_code == 200
    data2 = res2.json()

    assert "TR-4522" in data2["message"] or "order_lookup" in data2["tools_used"]
