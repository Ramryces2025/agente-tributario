from functools import lru_cache
from typing import Any

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="tax-agent-api", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")
    cors_origins_raw: str = Field(default="*", alias="CORS_ORIGINS")

    postgres_host: str = Field(default="postgres", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="tax_agent", alias="POSTGRES_DB")
    postgres_user: str = Field(default="tax_agent", alias="POSTGRES_USER")
    postgres_password: str = Field(default="tax_agent_password", alias="POSTGRES_PASSWORD")
    database_url: str = Field(
        default="sqlite:///./tax_agent.db",
        alias="DATABASE_URL",
    )

    qdrant_host: str = Field(default="qdrant", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_collection: str = Field(default="tax_documents", alias="QDRANT_COLLECTION")
    qdrant_upsert_batch_size: int = Field(default=64, alias="QDRANT_UPSERT_BATCH_SIZE", ge=1, le=1000)

    ollama_base_url: str = Field(default="http://ollama:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="qwen2.5:3b", alias="OLLAMA_MODEL")
    ollama_embedding_model: str = Field(
        default="nomic-embed-text",
        alias="OLLAMA_EMBEDDING_MODEL",
    )

    rag_top_k: int = Field(default=6, alias="RAG_TOP_K", ge=1, le=20)
    rag_chunk_size: int = Field(default=1000, alias="RAG_CHUNK_SIZE", ge=200, le=4000)
    rag_chunk_overlap: int = Field(default=150, alias="RAG_CHUNK_OVERLAP", ge=0, le=1000)
    rag_min_score: float = Field(default=0.5, alias="RAG_MIN_SCORE", ge=0.0, le=1.0)

    agent_max_steps: int = Field(default=8, alias="AGENT_MAX_STEPS", ge=1, le=20)
    agent_default_policy: str = Field(default="balanced", alias="AGENT_DEFAULT_POLICY")
    rl_enabled: bool = Field(default=True, alias="RL_ENABLED")
    upload_max_mb: int = Field(default=25, alias="UPLOAD_MAX_MB", ge=1, le=200)

    @computed_field  # type: ignore[misc]
    @property
    def cors_origins(self) -> list[str]:
        value = self.cors_origins_raw.strip()
        if not value:
            return ["*"]
        return [item.strip() for item in value.split(",")]

    def as_dict(self) -> dict[str, Any]:
        return self.model_dump()


@lru_cache
def get_settings() -> Settings:
    return Settings()
