"""Embedding generation — OpenAI, Sentence Transformers, or hash fallback."""

import logging

from app.config import Settings, get_settings
from app.services.ai.hash_embeddings import HashEmbeddings

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._embeddings, self._dimension = self._build_embeddings()

    def _build_embeddings(self):
        if self._settings.openai_api_key and self._settings.use_openai_embeddings:
            from langchain_openai import OpenAIEmbeddings

            return (
                OpenAIEmbeddings(
                    model=self._settings.embedding_model,
                    openai_api_key=self._settings.openai_api_key,
                    openai_api_base=self._settings.openai_base_url,
                ),
                1536,
            )
        if self._settings.use_local_embeddings:
            try:
                from langchain_community.embeddings import HuggingFaceEmbeddings

                return (
                    HuggingFaceEmbeddings(model_name=self._settings.local_embedding_model),
                    384,
                )
            except Exception as exc:
                logger.warning("HuggingFace embeddings unavailable (%s). Using hash fallback.", exc)
        if not self._settings.use_openai_embeddings and not self._settings.use_local_embeddings:
            logger.debug("Using offline hash embeddings for local development.")
            return HashEmbeddings(dimension=384), 384
        logger.warning("Using hash-based embedding fallback.")
        return HashEmbeddings(dimension=384), 384

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        try:
            return self._embeddings.embed_documents(texts)
        except Exception as exc:
            logger.debug("Embedding failed (%s). Using hash fallback.", exc)
            return HashEmbeddings(dimension=self._dimension).embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        try:
            return self._embeddings.embed_query(text)
        except Exception as exc:
            logger.debug("Embedding failed (%s). Using hash fallback.", exc)
            return HashEmbeddings(dimension=self._dimension).embed_query(text)
