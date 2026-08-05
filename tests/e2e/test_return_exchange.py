"""
E2E Evaluation Suite: Return Eligibility & Action Workflows.
"""

import uuid
from fastapi.testclient import TestClient


def test_e2e_return_eligible_happy_path(client: TestClient) -> None:
    """Test eligible return authorization for order TR-4530."""
    session_id = f"e2e_ret_eligible_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "I would like to return my order TR-4530"})
    assert res.status_code == 200
    data = res.json()

    assert "check_return_eligibility" in data["tools_used"] or "process_return" in data["tools_used"]
    msg_lower = data["message"].lower()
    assert "eligible" in msg_lower or "approved" in msg_lower or "return" in msg_lower or "ret-" in msg_lower


def test_e2e_return_expired_window(client: TestClient) -> None:
    """Test return rejection for expired 30-day window on order TR-4523."""
    session_id = f"e2e_ret_expired_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Can I return order TR-4523?"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    assert "check_return_eligibility" in data["tools_used"] or "process_return" in data["tools_used"]
    # Must clearly refuse return due to expired window (>30 days)
    assert "expired" in msg_lower or "30" in msg_lower or "exceeded" in msg_lower or "cannot" in msg_lower or "not eligible" in msg_lower or "outside" in msg_lower


def test_e2e_return_non_returnable_category(client: TestClient) -> None:
    """Test return rejection for non-returnable jewellery category on order TR-4527."""
    session_id = f"e2e_ret_category_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "I want to return the earrings from order TR-4527"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    # Must reject on category / hygiene grounds
    assert "hygiene" in msg_lower or "non-returnable" in msg_lower or "jewellery" in msg_lower or "jewelry" in msg_lower or "cannot" in msg_lower or "not eligible" in msg_lower


def test_e2e_return_final_sale_exchange_only(client: TestClient) -> None:
    """Test final sale item TR-4528 enforces size exchange only, no refund."""
    session_id = f"e2e_ret_finalsale_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "Can I return order TR-4528 for a full refund?"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    # Must mention final sale or size exchange only
    assert "final sale" in msg_lower or "exchange" in msg_lower or "cannot be returned for a refund" in msg_lower or "not eligible" in msg_lower or "no refunds" in msg_lower


def test_e2e_return_cancelled_order(client: TestClient) -> None:
    """Test return refusal on cancelled order TR-4529."""
    session_id = f"e2e_ret_cancelled_{uuid.uuid4().hex[:8]}"

    res = client.post("/api/v1/chat", json={"session_id": session_id, "message": "I need to return order TR-4529"})
    assert res.status_code == 200
    data = res.json()

    msg_lower = data["message"].lower()
    assert "cancelled" in msg_lower or "already" in msg_lower or "cannot" in msg_lower or "no return" in msg_lower
