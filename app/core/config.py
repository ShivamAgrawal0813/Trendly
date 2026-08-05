"""
Application Configuration Module.

Uses pydantic-settings to load and validate environment settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # App General Settings
    APP_NAME: str = "Trendly AI Support Assistant"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Data Source Settings
    ORDERS_FILE_PATH: str = "data/orders.json"

    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Groq LLM Configuration (Placeholder for Phase 4)
    GROQ_PRIMARY_API_KEY: str = ""
    GROQ_FALLBACK_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_MAX_RETRIES: int = 3
    GROQ_RETRY_DELAY: float = 1.0

    # Gemini Embeddings Configuration
    GEMINI_API_KEY: str = ""
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"

    # Qdrant Vector Database Configuration (Project Specific)
    QDRANT_URL: str = ""
    QDRANT_CLUSTER_ENDPOINT: str = ""
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION_NAME: str = "trendly_policy_v1"
    FORCE_POLICY_REINDEX: bool = False
    INDEX_METADATA_FILE: str = "data/policy_index_metadata.json"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )


settings = Settings()
