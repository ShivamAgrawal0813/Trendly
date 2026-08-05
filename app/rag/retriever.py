"""
Policy Vector Retriever.

Orchestrates embedding generation and vector similarity search against Qdrant collection (trendly_policy_v1).
"""

from typing import Any, Dict, List, Optional
from app.core.logging import logger
from app.rag.embeddings import EmbeddingService, embedding_service as default_embedder
from app.rag.qdrant_client import QdrantService, qdrant_service as default_qdrant


class PolicyRetriever:
    """Retrieves top matching policy chunks for a given question vector."""

    def __init__(
        self,
        embedder: Optional[EmbeddingService] = None,
        vector_db: Optional[QdrantService] = None,
    ):
        self.embedder = embedder or default_embedder
        self.vector_db = vector_db or default_qdrant

    def retrieve(self, question: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Embed question and perform vector similarity search in Qdrant.

        Returns list of top matching chunks with similarity scores.
        """
        if not question or not question.strip():
            logger.warning("Empty question provided to PolicyRetriever")
            return []

        logger.info(f"Retrieving top {top_k} policy context chunks for question: '{question[:60]}...'")

        try:
            # 1. Generate query embedding vector
            query_vector = self.embedder.generate_embedding(question)

            # 2. Perform Qdrant similarity search
            hits = self.vector_db.search_similarity(query_vector=query_vector, top_k=top_k)
            return hits
        except Exception as e:
            logger.warning(f"Policy vector retrieval notice ({str(e)}). Returning empty hits.")
            return []


# Module Singleton Instance
policy_retriever = PolicyRetriever()
