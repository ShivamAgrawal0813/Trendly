"""
Qdrant Vector Database Service.

Manages connection to Qdrant cluster, collection management,
vector point upserts, and cosine similarity search.
Enforces project collection isolation via settings.QDRANT_COLLECTION_NAME (trendly_policy_v1).
"""

from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from app.core.config import settings
from app.core.exceptions import ExternalServiceException
from app.core.logging import logger
from app.rag.chunker import PolicyChunk

DEFAULT_VECTOR_SIZE = 768


class QdrantService:
    """Manages Qdrant vector database interactions for trendly_policy_v1 collection."""

    def __init__(
        self,
        url: Optional[str] = None,
        api_key: Optional[str] = None,
        collection_name: Optional[str] = None,
        vector_size: int = DEFAULT_VECTOR_SIZE,
    ):
        raw_url = url or settings.QDRANT_CLUSTER_ENDPOINT or settings.QDRANT_URL or "http://localhost:6333"
        raw_key = api_key if api_key is not None else settings.QDRANT_API_KEY

        self.url = raw_url.strip().strip('"').strip("'")
        self.api_key = raw_key.strip().strip('"').strip("'")
        self.collection_name = collection_name or settings.QDRANT_COLLECTION_NAME
        self.vector_size = vector_size

        # Enforce project isolation constraint
        if self.collection_name != "trendly_policy_v1":
            logger.warning(
                f"Collection name '{self.collection_name}' overridden to project requirement 'trendly_policy_v1'"
            )
            self.collection_name = "trendly_policy_v1"

        self._client: Optional[QdrantClient] = None

    def get_client(self) -> QdrantClient:
        """Lazy initialization of QdrantClient targetting remote Qdrant cluster."""
        if self._client is None:
            if self.url == ":memory:":
                logger.info(f"Initialized in-memory Qdrant client for collection '{self.collection_name}'")
                self._client = QdrantClient(location=":memory:")
            else:
                try:
                    effective_key = self.api_key if self.api_key else None
                    if effective_key:
                        self._client = QdrantClient(
                            url=self.url,
                            api_key=effective_key,
                            check_compatibility=False,
                        )
                    else:
                        self._client = QdrantClient(
                            url=self.url,
                            check_compatibility=False,
                        )
                    logger.info(f"Initialized Qdrant client targetting cluster endpoint '{self.url}' and collection '{self.collection_name}'")
                except Exception as e:
                    logger.error(f"Failed to connect to Qdrant cluster at '{self.url}': {str(e)}")
                    raise ExternalServiceException(
                        message=f"Failed to connect to Qdrant cluster: {str(e)}",
                        service_name="qdrant",
                    ) from e
        return self._client

    def collection_exists(self) -> bool:
        """Check if collection exists and contains vector points."""
        try:
            client = self.get_client()
            collections = client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            if not exists:
                return False
            count_info = client.count(collection_name=self.collection_name)
            return count_info.count > 0
        except Exception as e:
            logger.warning(f"Notice checking Qdrant collection status: {str(e)}")
            return False

    def recreate_collection(self, vector_size: Optional[int] = None) -> None:
        """Delete and recreate Qdrant collection for forced re-indexing."""
        if vector_size and vector_size > 0:
            self.vector_size = vector_size

        client = self.get_client()
        try:
            collections = client.get_collections().collections
            if any(c.name == self.collection_name for c in collections):
                client.delete_collection(collection_name=self.collection_name)
                logger.info(f"Deleted existing Qdrant collection '{self.collection_name}' for re-indexing")
        except Exception as e:
            logger.warning(f"Notice deleting Qdrant collection: {str(e)}")

        self.ensure_collection_exists(vector_size=self.vector_size)

    def ensure_collection_exists(self, vector_size: Optional[int] = None) -> None:
        """Create Qdrant collection if it does not exist."""
        if vector_size and vector_size > 0:
            self.vector_size = vector_size

        client = self.get_client()
        try:
            collections = client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)

            if not exists:
                logger.info(f"Creating Qdrant collection '{self.collection_name}' with vector size {self.vector_size}")
                client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=qmodels.VectorParams(
                        size=self.vector_size,
                        distance=qmodels.Distance.COSINE,
                    ),
                )
                logger.info(f"Successfully created Qdrant collection '{self.collection_name}'")
            else:
                logger.info(f"Qdrant collection '{self.collection_name}' already exists")
        except Exception as e:
            logger.error(f"Failed to create or verify Qdrant collection '{self.collection_name}': {str(e)}")
            raise ExternalServiceException(
                message=f"Failed to verify Qdrant collection '{self.collection_name}': {str(e)}",
                service_name="qdrant",
            ) from e

    def upsert_chunks(self, chunks: List[PolicyChunk], embeddings: List[List[float]]) -> int:
        """Upsert text chunks and corresponding embedding vectors into Qdrant."""
        if not chunks or not embeddings or len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings lists must be non-empty and equal in length")

        vec_dim = len(embeddings[0])
        self.ensure_collection_exists(vector_size=vec_dim)
        client = self.get_client()

        points = []
        for chunk, vector in zip(chunks, embeddings):
            payload = {
                "text": chunk.text,
                "source": chunk.metadata.get("source", "trendly_policy.md"),
                "chunk_id": chunk.chunk_id,
            }
            points.append(
                qmodels.PointStruct(
                    id=chunk.chunk_id,
                    vector=vector,
                    payload=payload,
                )
            )

        try:
            client.upsert(
                collection_name=self.collection_name,
                points=points,
            )
            logger.info(f"Successfully upserted {len(points)} vector points into '{self.collection_name}'")
            return len(points)
        except Exception as e:
            logger.error(f"Failed to upsert points into Qdrant collection '{self.collection_name}': {str(e)}")
            raise ExternalServiceException(
                message=f"Failed to upsert vectors into Qdrant: {str(e)}",
                service_name="qdrant",
            ) from e

    def search_similarity(self, query_vector: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """Perform vector similarity search against trendly_policy_v1 collection using query_points API."""
        try:
            client = self.get_client()

            # Modern QdrantClient method
            if hasattr(client, "query_points"):
                response = client.query_points(
                    collection_name=self.collection_name,
                    query=query_vector,
                    limit=top_k,
                )
                points = getattr(response, "points", [])
            elif hasattr(client, "search"):
                points = client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=top_k,
                )
            else:
                points = []

            hits = []
            for pt in points:
                payload = getattr(pt, "payload", {}) or {}
                score = getattr(pt, "score", 0.0)
                hits.append(
                    {
                        "text": payload.get("text", ""),
                        "source": payload.get("source", "trendly_policy.md"),
                        "chunk_id": payload.get("chunk_id", -1),
                        "score": float(score),
                    }
                )

            logger.info(f"Similarity search in '{self.collection_name}' returned {len(hits)} matching chunks")
            return hits
        except Exception as e:
            logger.error(f"Vector search failed in collection '{self.collection_name}': {str(e)}")
            # Return empty list on connection/offline errors to prevent application crash
            return []


# Module Singleton Instance
qdrant_service = QdrantService()
