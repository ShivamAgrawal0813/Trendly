"""
Policy Repository Layer.

Provides high-level data access for policy vector collection.
"""

from typing import Any, Dict, List, Optional
from app.rag.chunker import PolicyChunk
from app.rag.qdrant_client import QdrantService, qdrant_service as default_qdrant


class PolicyRepository:
    """Vector database repository interface for policy documents."""

    def __init__(self, vector_service: Optional[QdrantService] = None):
        self.vector_service = vector_service or default_qdrant

    def add_policy_chunks(self, chunks: List[PolicyChunk], embeddings: List[List[float]]) -> int:
        """Upsert text chunks and embedding vectors into Qdrant collection."""
        return self.vector_service.upsert_chunks(chunks=chunks, embeddings=embeddings)

    def search_policy(self, query_vector: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """Search policy vectors using pre-computed embedding vector."""
        return self.vector_service.search_similarity(query_vector=query_vector, top_k=top_k)


# Module Singleton Instance
policy_repository = PolicyRepository()
