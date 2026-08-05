"""
Unit Tests for Persistent Qdrant Policy Indexing.
"""

import json
import os
from unittest.mock import MagicMock
from app.rag.chunker import PolicyChunk
from app.services.policy_service import calculate_file_hash, index_policy_document, save_index_metadata


def test_indexing_fresh_environment(tmp_path):
    """Test 1: Fresh environment when collection is missing -> generates Gemini embeddings & saves metadata."""
    policy_file = tmp_path / "test_policy.md"
    meta_file = tmp_path / "index_metadata.json"
    policy_file.write_text("# Test Policy\nThis is a test policy document for fresh indexing.", encoding="utf-8")

    # Mock QdrantService
    mock_qdrant = MagicMock()
    mock_qdrant.collection_exists.return_value = False
    mock_qdrant.collection_name = "trendly_policy_v1"
    mock_qdrant.upsert_chunks.return_value = 1

    # Mock EmbeddingService
    mock_embedder = MagicMock()
    mock_embedder.generate_embeddings_batch.return_value = [[0.1] * 768]

    count = index_policy_document(
        policy_path=str(policy_file),
        metadata_path=str(meta_file),
        vector_service=mock_qdrant,
        embedder=mock_embedder,
        force_reindex=False,
    )

    assert count == 1
    mock_embedder.generate_embeddings_batch.assert_called_once()
    mock_qdrant.upsert_chunks.assert_called_once()
    assert os.path.exists(meta_file)

    with open(meta_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["policy_hash"] == calculate_file_hash(str(policy_file))
        assert data["chunks_count"] == 1


def test_indexing_existing_collection_skip_embeddings(tmp_path):
    """Test 2: Existing collection with matching hash -> skips Gemini embedding API call & reuses vectors."""
    policy_file = tmp_path / "test_policy.md"
    meta_file = tmp_path / "index_metadata.json"
    content = "# Test Policy\nMatching content."
    policy_file.write_text(content, encoding="utf-8")

    curr_hash = calculate_file_hash(str(policy_file))
    save_index_metadata(str(meta_file), {"policy_hash": curr_hash, "chunks_count": 15})

    mock_qdrant = MagicMock()
    mock_qdrant.collection_exists.return_value = True
    mock_qdrant.collection_name = "trendly_policy_v1"

    mock_embedder = MagicMock()

    count = index_policy_document(
        policy_path=str(policy_file),
        metadata_path=str(meta_file),
        vector_service=mock_qdrant,
        embedder=mock_embedder,
        force_reindex=False,
    )

    assert count == 15
    # Gemini embedding API must NOT be called on second startup
    mock_embedder.generate_embeddings_batch.assert_not_called()
    mock_qdrant.upsert_chunks.assert_not_called()


def test_indexing_policy_changed(tmp_path):
    """Test 3: Policy document content changed -> triggers re-indexing and new embeddings."""
    policy_file = tmp_path / "test_policy.md"
    meta_file = tmp_path / "index_metadata.json"

    # Save metadata with old hash
    save_index_metadata(str(meta_file), {"policy_hash": "old_hash_12345", "chunks_count": 5})

    # Write new content
    policy_file.write_text("# Updated Policy\nNew policy terms added.", encoding="utf-8")

    mock_qdrant = MagicMock()
    mock_qdrant.collection_exists.return_value = True
    mock_qdrant.collection_name = "trendly_policy_v1"
    mock_qdrant.upsert_chunks.return_value = 1

    mock_embedder = MagicMock()
    mock_embedder.generate_embeddings_batch.return_value = [[0.2] * 768]

    count = index_policy_document(
        policy_path=str(policy_file),
        metadata_path=str(meta_file),
        vector_service=mock_qdrant,
        embedder=mock_embedder,
        force_reindex=False,
    )

    assert count == 1
    mock_embedder.generate_embeddings_batch.assert_called_once()
    mock_qdrant.upsert_chunks.assert_called_once()


def test_indexing_force_reindex(tmp_path):
    """Test 4: force_reindex=True -> deletes existing collection and regenerates embeddings."""
    policy_file = tmp_path / "test_policy.md"
    meta_file = tmp_path / "index_metadata.json"
    policy_file.write_text("# Test Policy\nForce reindex test.", encoding="utf-8")

    mock_qdrant = MagicMock()
    mock_qdrant.collection_exists.return_value = True
    mock_qdrant.collection_name = "trendly_policy_v1"
    mock_qdrant.upsert_chunks.return_value = 1

    mock_embedder = MagicMock()
    mock_embedder.generate_embeddings_batch.return_value = [[0.3] * 768]

    count = index_policy_document(
        policy_path=str(policy_file),
        metadata_path=str(meta_file),
        vector_service=mock_qdrant,
        embedder=mock_embedder,
        force_reindex=True,
    )

    assert count == 1
    mock_qdrant.recreate_collection.assert_called_once()
    mock_embedder.generate_embeddings_batch.assert_called_once()
    mock_qdrant.upsert_chunks.assert_called_once()
