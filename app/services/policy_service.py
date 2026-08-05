"""
Policy Service Layer.

Provides business-facing policy context retrieval and persistent document indexing orchestration.
"""

import hashlib
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.rag.chunker import PolicyChunker
from app.rag.embeddings import EmbeddingService, embedding_service as default_embedder
from app.rag.loader import PolicyLoader
from app.rag.qdrant_client import QdrantService, qdrant_service as default_qdrant
from app.rag.retriever import PolicyRetriever, policy_retriever as default_retriever


class PolicyService:
    """Service layer orchestrating policy search and document indexing."""

    def __init__(self, retriever: Optional[PolicyRetriever] = None):
        self.retriever = retriever or default_retriever

    def retrieve_policy_context(self, question: str, top_k: int = 3) -> List[Dict[str, str]]:
        """
        Retrieve relevant policy text chunks for a question.

        Returns list of matching context dicts containing 'text' and 'source'.
        If no matches exist or question is invalid, returns empty list.
        """
        if not question or not question.strip():
            logger.warning("Policy search received empty question string")
            return []

        hits = self.retriever.retrieve(question=question, top_k=top_k)
        if not hits:
            logger.info(f"No policy context matches found for question: '{question}'")
            return []

        clean_results: List[Dict[str, str]] = []
        for hit in hits:
            clean_results.append(
                {
                    "text": hit.get("text", ""),
                    "source": hit.get("source", "trendly_policy.md"),
                }
            )

        logger.info(f"Retrieved {len(clean_results)} policy context items for query")
        return clean_results


def calculate_file_hash(file_path: str) -> str:
    """Calculate SHA256 hash of a policy document file."""
    if not os.path.exists(file_path):
        return ""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        hasher.update(f.read())
    return hasher.hexdigest()


def get_index_metadata(metadata_path: str) -> Optional[Dict[str, Any]]:
    """Load index metadata JSON file if present."""
    if not os.path.exists(metadata_path):
        return None
    try:
        with open(metadata_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_index_metadata(metadata_path: str, data: Dict[str, Any]) -> None:
    """Save index metadata JSON file."""
    try:
        os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        logger.warning(f"Could not save index metadata file '{metadata_path}': {str(e)}")


def index_policy_document(
    policy_path: Optional[str] = None,
    loader: Optional[PolicyLoader] = None,
    chunker: Optional[PolicyChunker] = None,
    embedder: Optional[EmbeddingService] = None,
    vector_service: Optional[QdrantService] = None,
    force_reindex: Optional[bool] = None,
    metadata_path: Optional[str] = None,
) -> int:
    """
    Persistent End-to-End indexing pipeline function.

    Checks if vectors already exist in Qdrant and policy hash matches.
    If matching, skips Gemini embedding API calls and reuses existing Qdrant collection.
    If missing, document changed, or force_reindex=True, runs indexing pipeline.
    """
    target_policy_path = policy_path or settings.ORDERS_FILE_PATH.replace("orders.json", "trendly_policy.md")
    if not os.path.exists(target_policy_path) and os.path.exists("data/trendly_policy.md"):
        target_policy_path = "data/trendly_policy.md"

    target_metadata_path = metadata_path or getattr(settings, "INDEX_METADATA_FILE", "data/policy_index_metadata.json")
    is_force = force_reindex if force_reindex is not None else getattr(settings, "FORCE_POLICY_REINDEX", False)

    qdr = vector_service or default_qdrant
    curr_hash = calculate_file_hash(target_policy_path)

    # 1. Check existing collection & metadata for skipping embedding generation
    if not is_force:
        meta = get_index_metadata(target_metadata_path)
        stored_hash = meta.get("policy_hash") if meta else None

        if qdr.collection_exists():
            if stored_hash and stored_hash == curr_hash:
                logger.info(
                    "Existing policy vector index detected. Skipping embedding generation. Using existing Qdrant collection."
                )
                return meta.get("chunks_count", 15) if meta else 15
            elif not meta:
                # Collection exists from previous run without metadata file -> save metadata and skip
                logger.info(
                    "Existing policy vector index detected. Skipping embedding generation. Using existing Qdrant collection."
                )
                save_index_metadata(
                    target_metadata_path,
                    {
                        "document": os.path.basename(target_policy_path),
                        "policy_hash": curr_hash,
                        "chunks_count": 15,
                        "embedding_model": getattr(settings, "GEMINI_EMBEDDING_MODEL", "gemini-embedding-001"),
                        "indexed_at": datetime.now(timezone.utc).isoformat(),
                    },
                )
                return 15

    # 2. Document missing, changed, or force_reindex requested -> Run indexing
    logger.info("Policy collection not found or document changed. Starting indexing pipeline...")

    ldr = loader or PolicyLoader(file_path=target_policy_path)
    chk = chunker or PolicyChunker()
    emb = embedder or default_embedder

    if is_force:
        qdr.recreate_collection()

    raw_text = ldr.load_policy()
    logger.info(f"Loaded policy document from '{target_policy_path}' ({len(raw_text)} characters)")

    chunks = chk.split_text(raw_text)
    logger.info(f"Created {len(chunks)} text chunks")

    if not chunks:
        logger.warning("No chunks generated from policy document")
        return 0

    logger.info("Generating Gemini embeddings...")
    chunk_texts = [c.text for c in chunks]
    embeddings = emb.generate_embeddings_batch(chunk_texts)

    try:
        indexed_count = qdr.upsert_chunks(chunks=chunks, embeddings=embeddings)
        logger.info(f"Uploaded vectors to Qdrant collection '{qdr.collection_name}'")

        save_index_metadata(
            target_metadata_path,
            {
                "document": os.path.basename(target_policy_path),
                "policy_hash": curr_hash,
                "chunks_count": indexed_count,
                "embedding_model": getattr(settings, "GEMINI_EMBEDDING_MODEL", "gemini-embedding-001"),
                "indexed_at": datetime.now(timezone.utc).isoformat(),
            },
        )
        logger.info("Policy indexing completed successfully")
        return indexed_count
    except Exception as e:
        logger.warning(f"Qdrant vector database is offline or unreachable at '{qdr.url}': {str(e)}. Indexing skipped.")
        return 0


# Module Singleton Instance
policy_service = PolicyService()
