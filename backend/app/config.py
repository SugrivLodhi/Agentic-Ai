"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "SoundForge AI"
    app_version: str = "1.0.0"
    debug: bool = False

    # Database
    database_url: str = "postgresql+asyncpg://soundforge:soundforge@postgres:5432/soundforge_db"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # Qdrant
    qdrant_url: str = "http://qdrant:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "product_embeddings"

    # OpenAI / compatible API
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    ssl_verify: bool = False  # Set true in production behind proper certs
    use_openai_llm: bool = True  # Set false for instant offline catalog chat

    # Fallback local embeddings when OpenAI key is absent
    use_local_embeddings: bool = True
    use_openai_embeddings: bool = False  # Set true once SSL/network allows embedding API
    local_embedding_model: str = "all-MiniLM-L6-v2"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://frontend:80"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
