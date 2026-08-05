"""
Unit tests for PolicySearchTool.
"""

from unittest.mock import MagicMock
from app.tools.implementations.policy_tool import PolicySearchTool


def test_policy_search_tool_mocked():
    """Test policy search tool with mocked PolicyService."""
    mock_service = MagicMock()
    mock_service.retrieve_policy_context.return_value = [
        {"text": "Items may be returned within 30 days.", "source": "trendly_policy.md"}
    ]

    tool = PolicySearchTool(policy_srv=mock_service)
    res = tool.execute({"query": "What is the return window?", "top_k": 1})

    assert res.success is True
    assert len(res.data["results"]) == 1
    assert res.data["results"][0]["text"] == "Items may be returned within 30 days."
