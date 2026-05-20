from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── OpenAI ─────────────────────────────────────────────
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")

    # ── Qdrant ──────────────────────────────────────────────
    QDRANT_URL: str = Field(default="http://localhost:6333")
    QDRANT_API_KEY: str = Field(default="")

    # ── Redis ───────────────────────────────────────────────
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # ── MinIO ───────────────────────────────────────────────
    MINIO_ENDPOINT: str = Field(default="localhost:9000")
    MINIO_ACCESS_KEY: str = Field(default="minioadmin")
    MINIO_SECRET_KEY: str = Field(default="minioadmin")
    MINIO_BUCKET: str = Field(default="resumes")
    MINIO_SECURE: bool = Field(default=False)

    # ── PostgreSQL ──────────────────────────────────────────
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/recruitment"
    )

    # ── Main backend ────────────────────────────────────────
    MAIN_BACKEND_URL: str = Field(default="http://localhost:8000")

    # ── Model config ────────────────────────────────────────
    EMBEDDING_MODEL: str = Field(default="text-embedding-3-small")
    LLM_MODEL: str = Field(default="gpt-4o-mini")
    CHUNK_SIZE: int = Field(default=800)
    CHUNK_OVERLAP: int = Field(default=100)
    MAX_CONTEXT_TOKENS: int = Field(default=4000)

    # ── Qdrant collection ───────────────────────────────────
    QDRANT_COLLECTION_PREFIX: str = Field(default="recruitment")

    # ── Logging / runtime ───────────────────────────────────
    LOG_LEVEL: str = Field(default="INFO")
    ENVIRONMENT: str = Field(default="production")
    PORT: int = Field(default=8001)

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return upper

    @property
    def resume_collection(self) -> str:
        return f"{self.QDRANT_COLLECTION_PREFIX}_resumes"

    @property
    def jd_collection(self) -> str:
        return f"{self.QDRANT_COLLECTION_PREFIX}_job_descriptions"

    @property
    def qdrant_api_key_or_none(self) -> str | None:
        return self.QDRANT_API_KEY if self.QDRANT_API_KEY else None


settings = Settings()
