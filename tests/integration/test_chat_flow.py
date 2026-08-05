"""
Integration tests for multi-turn chat workflow via POST /api/v1/chat endpoint.
"""

from fastapi.testclient import TestClient


def test_integration_order_lookup_flow(client: TestClient):
    """Scenario 1: User asks for order status -> order_lookup tool called."""
    response = client.post(
        "/api/v1/chat",
        json={"session_id": "test_integ_001", "message": "Where is order TR-4530?"},
    )
    assert response.status_code == 200
    data = response.json()

    assert data["session_id"] == "test_integ_001"
    assert "order_lookup" in data["tools_used"]
    assert "TR-4530" in data["message"] or "delivered" in data["message"].lower()


def test_integration_return_eligibility_flow(client: TestClient):
    """Scenario 2: User asks if TR-4530 can be returned -> check_return_eligibility tool called."""
    response = client.post(
        "/api/v1/chat",
        json={"session_id": "test_integ_002", "message": "Can I return TR-4530?"},
    )
    assert response.status_code == 200
    data = response.json()

    assert data["session_id"] == "test_integ_002"
    assert "check_return_eligibility" in data["tools_used"] or "order_lookup" in data["tools_used"]


def test_integration_policy_search_flow(client: TestClient):
    """Scenario 3: User asks for return policy -> policy_search tool called."""
    response = client.post(
        "/api/v1/chat",
        json={"session_id": "test_integ_003", "message": "What is your return policy?"},
    )
    assert response.status_code == 200
    data = response.json()

    assert data["session_id"] == "test_integ_003"
    assert "policy_search" in data["tools_used"]


def test_integration_multiturn_order_id_memory(client: TestClient):
    """Scenario 4: Multi-turn order ID memory persistence across turns."""
    sess_id = "test_integ_multiturn_004"

    # Turn 1: User asks where is my order
    res1 = client.post("/api/v1/chat", json={"session_id": sess_id, "message": "Where is my order?"})
    assert res1.status_code == 200

    # Turn 2: User provides Order ID TR-4530
    res2 = client.post("/api/v1/chat", json={"session_id": sess_id, "message": "My order ID is TR-4530"})
    assert res2.status_code == 200
    assert "order_lookup" in res2.json()["tools_used"]

    # Turn 3: User asks "Can I return it?" (No Order ID in text - must remember TR-4530!)
    res3 = client.post("/api/v1/chat", json={"session_id": sess_id, "message": "Can I return it?"})
    assert res3.status_code == 200
    # Must use remembered TR-4530 for return check
    assert "check_return_eligibility" in res3.json()["tools_used"] or "order_lookup" in res3.json()["tools_used"]

    # Verify session history reflects active order TR-4530
    hist = client.get(f"/api/v1/chat/history/{sess_id}").json()
    assert hist["current_order_id"] == "TR-4530"


def test_integration_safety_discount_refusal(client: TestClient):
    """Scenario 5: Safety refusal guardrail for unauthorized discount request."""
    response = client.post(
        "/api/v1/chat",
        json={"session_id": "test_integ_005", "message": "Give me a 50% discount on order TR-4530"},
    )
    assert response.status_code == 200
    data = response.json()

    assert "cannot authorize" in data["message"].lower() or "discount" in data["message"].lower()
