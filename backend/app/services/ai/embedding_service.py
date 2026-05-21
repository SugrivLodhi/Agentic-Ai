"""Embedding generation — OpenAI or local Sentence Transformers fallback."""

from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

from app.config import Settings, get_settings


class EmbeddingService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._embeddings = self._build_embeddings()
        self._dimension = self._resolve_dimension()

    def _build_embeddings(self):
        if self._settings.openai_api_key:
            return OpenAIEmbeddings(
                model=self._settings.embedding_model,
                openai_api_key=self._settings.openai_api_key,
                openai_api_base=self._settings.openai_base_url,
            )
        if self._settings.use_local_embeddings:
            return HuggingFaceEmbeddings(model_name=self._settings.local_embedding_model)
        raise RuntimeError("No embedding provider configured. Set OPENAI_API_KEY or enable local embeddings.")

    def _resolve_dimension(self) -> int:
        if self._settings.openai_api_key:
            # text-embedding-3-small default dimension
            return 1536
        return 384  # all-MiniLM-L6-v2

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embeddings.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._embeddings.embed_query(text)
