"""
Unit tests for QdrantService vector database wrapper.
"""

from unittest.mock import MagicMock
from app.rag.qdrant_client import QdrantService


def test_qdrant_service_enforces_collection_name():
    """Verify QdrantService strictly enforces trendly_policy_v1 collection name."""
    service = QdrantService(collection_name="invalid_collection_name")
    assert service.collection_name == "trendly_policy_v1"


def test_qdrant_service_search_mocked():
    """Test Qdrant similarity search with mocked QdrantClient using query_points."""
    mock_client = MagicMock()
    mock_hit = MagicMock()
    mock_hit.payload = {
        "text": "Items may be returned within 30 calendar days.",
        "source": "trendly_policy.md",
        "chunk_id": 4,
    }
    mock_hit.score = 0.88
    
    mock_response = MagicMock()
    mock_response.points = [mock_hit]
    mock_client.query_points.return_value = mock_response

    service = QdrantService()
    service._client = mock_client

    dummy_vector = [0.1] * 768
    results = service.search_similarity(query_vector=dummy_vector, top_k=1)

    assert len(results) == 1
    assert results[0]["text"] == "Items may be returned within 30 calendar days."
    assert results[0]["score"] == 0.88
    mock_client.query_points.assert_called_once_with(
        collection_name="trendly_policy_v1",
        query=dummy_vector,
        limit=1,
    )
