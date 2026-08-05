"""
Integration / REST API tests for GET /api/v1/tools endpoint.
"""

from fastapi.testclient import TestClient


def test_get_tools_list_endpoint(client: TestClient):
    """Test GET /api/v1/tools returns list of registered tools."""
    response = client.get("/api/v1/tools")
    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    tool_names = [t["name"] for t in data["tools"]]

    assert "order_lookup" in tool_names
    assert "policy_search" in tool_names
    assert "check_return_eligibility" in tool_names
    assert "process_return" in tool_names
    assert "check_exchange_eligibility" in tool_names
    assert "process_exchange" in tool_names
    assert "escalate_to_human" in tool_names
