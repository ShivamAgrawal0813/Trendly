"""
Unit tests for PolicyService retrieval flow using mocks.
"""

from unittest.mock import MagicMock
from app.services.policy_service import PolicyService


def test_retrieve_policy_context_mocked():
    """Test policy context retrieval with mocked retriever."""
    mock_retriever = MagicMock()
    mock_retriever.retrieve.return_value = [
        {
            "text": "Items may be returned within 30 calendar days.",
            "source": "trendly_policy.md",
            "score": 0.85,
        }
    ]

    service = PolicyService(retriever=mock_retriever)
    results = service.retrieve_policy_context("What is the return window?")

    assert len(results) == 1
    assert results[0]["text"] == "Items may be returned within 30 calendar days."
    assert results[0]["source"] == "trendly_policy.md"
    mock_retriever.retrieve.assert_called_once_with(question="What is the return window?", top_k=3)


def test_retrieve_policy_context_empty_query():
    """Test policy retrieval handles empty question string gracefully."""
    mock_retriever = MagicMock()
    service = PolicyService(retriever=mock_retriever)
    results = service.retrieve_policy_context("")
    assert results == []
    mock_retriever.retrieve.assert_not_called()
