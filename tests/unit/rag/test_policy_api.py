"""
Integration / REST API tests for Policy Search endpoint.
"""

from unittest.mock import patch
from fastapi.testclient import TestClient


def test_post_policy_search_endpoint(client: TestClient):
    """Test POST /api/v1/policy/search returns context results."""
    mock_results = [
        {
            "text": "Items may be returned within 30 calendar days.",
            "source": "trendly_policy.md",
        }
    ]

    with patch("app.api.v1.policy.policy_service.retrieve_policy_context", return_value=mock_results):
        response = client.post(
            "/api/v1/policy/search",
            json={"query": "What is the return window?", "top_k": 3},
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert len(data["results"]) == 1
        assert data["results"][0]["text"] == "Items may be returned within 30 calendar days."
        assert data["results"][0]["source"] == "trendly_policy.md"
