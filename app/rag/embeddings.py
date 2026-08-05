"""
Gemini Embedding Service.

Provides vector embedding generation using Gemini Embeddings API (google-genai).
Reads GEMINI_API_KEY securely from Settings. Includes fallback model resolution
to handle regional API version model availability.
"""

from typing import List, Optional
from app.core.config import settings
from app.core.exceptions import ExternalServiceException
from app.core.logging import logger

CANDIDATE_EMBEDDING_MODELS = [
    settings.GEMINI_EMBEDDING_MODEL,
    "text-embedding-004",
    "gemini-embedding-001",
    "embedding-001",
]


class EmbeddingService:
    """Generates vector embeddings for text via Gemini API."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name or settings.GEMINI_EMBEDDING_MODEL
        self._client = None

    def _get_client(self):
        """Lazy initialization of Google GenAI client."""
        if self._client is None:
            if not self.api_key:
                logger.error("Gemini API key is not configured in settings")
                raise ExternalServiceException(
                    message="GEMINI_API_KEY is not configured",
                    service_name="gemini_embeddings",
                )
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Gemini GenAI client: {str(e)}")
                raise ExternalServiceException(
                    message=f"Failed to initialize Gemini GenAI client: {str(e)}",
                    service_name="gemini_embeddings",
                ) from e
        return self._client

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for a single text string.

        Tries target model and fallback model candidates if a 404 is encountered.
        """
        if not text or not text.strip():
            logger.warning("Empty text string provided for embedding generation")
            return [0.0] * 768

        client = self._get_client()

        # Deduplicate candidate models starting with self.model_name
        models_to_try = []
        for m in [self.model_name] + CANDIDATE_EMBEDDING_MODELS:
            if m and m not in models_to_try:
                models_to_try.append(m)

        last_error = None
        for model in models_to_try:
            try:
                response = client.models.embed_content(
                    model=model,
                    contents=text,
                )
                embedding = self._extract_vector_from_response(response)
                logger.info(f"Generated embedding vector (dimension={len(embedding)}) using model='{model}'")
                # Update self.model_name to working model for future calls
                self.model_name = model
                return embedding
            except Exception as e:
                err_str = str(e)
                if "404" in err_str or "NOT_FOUND" in err_str:
                    logger.warning(f"Embedding model '{model}' returned 404 NOT_FOUND. Trying next fallback...")
                    last_error = e
                    continue
                logger.error(f"Gemini embedding API call failed on model '{model}': {err_str}")
                raise ExternalServiceException(
                    message=f"Gemini embedding service call failed: {err_str}",
                    service_name="gemini_embeddings",
                ) from e

        logger.error(f"All candidate embedding models failed: {str(last_error)}")
        raise ExternalServiceException(
            message=f"Gemini embedding service call failed for all model candidates: {str(last_error)}",
            service_name="gemini_embeddings",
        ) from last_error

    def _extract_vector_from_response(self, response) -> List[float]:
        """Extract vector float list from EmbedContentResponse object."""
        if hasattr(response, "embeddings") and response.embeddings:
            return list(response.embeddings[0].values)
        if hasattr(response, "embedding") and hasattr(response.embedding, "values"):
            return list(response.embedding.values)
        raise ValueError("Unexpected response structure from Gemini Embedding API")

    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embedding vectors for a batch of text strings."""
        if not texts:
            return []
        embeddings = []
        for text in texts:
            embeddings.append(self.generate_embedding(text))
        return embeddings


# Module Singleton Instance
embedding_service = EmbeddingService()
