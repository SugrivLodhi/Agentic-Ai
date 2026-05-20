from __future__ import annotations

import asyncio
from typing import Any

import httpx
import structlog
import tiktoken
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings

logger = structlog.get_logger(__name__)

BATCH_SIZE = 100


class EmbeddingService:
    def __init__(self) -> None:
        self._embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY,
            chunk_size=BATCH_SIZE,
            http_client=httpx.Client(verify=False),
            http_async_client=httpx.AsyncClient(verify=False),
        )
        self._tokenizer = tiktoken.encoding_for_model("text-embedding-3-small")

    # ── Embedding methods ───────────────────────────────────

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=30),
        reraise=True,
    )
    async def embed_text(self, text: str) -> list[float]:
        """Embed a single text string."""
        vectors = await self._embeddings.aembed_documents([text])
        return vectors[0]

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        Embed multiple texts in batches of BATCH_SIZE.
        Handles rate limits via retry on each batch.
        """
        if not texts:
            return []

        all_vectors: list[list[float]] = []
        batches = [texts[i : i + BATCH_SIZE] for i in range(0, len(texts), BATCH_SIZE)]

        for idx, batch in enumerate(batches):
            logger.debug("embedding_batch", batch=idx + 1, total=len(batches), size=len(batch))
            vectors = await self._embed_batch_with_retry(batch)
            all_vectors.extend(vectors)

        return all_vectors

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=2, min=2, max=60),
        reraise=True,
    )
    async def _embed_batch_with_retry(self, batch: list[str]) -> list[list[float]]:
        return await self._embeddings.aembed_documents(batch)

    async def embed_query(self, query: str) -> list[float]:
        """Embed a query string (uses query embedding endpoint)."""
        return await self._embeddings.aembed_query(query)

    # ── Token utilities ─────────────────────────────────────

    def count_tokens(self, text: str) -> int:
        """Count tokens using tiktoken for the embedding model."""
        return len(self._tokenizer.encode(text))

    def get_embedding_model_name(self) -> str:
        return settings.EMBEDDING_MODEL

    # ── Text chunking ───────────────────────────────────────

    def chunk_text(
        self,
        text: str,
        chunk_size: int | None = None,
        overlap: int | None = None,
    ) -> list[dict[str, Any]]:
        """
        Split text into overlapping chunks using LangChain's RecursiveCharacterTextSplitter.
        Returns list of dicts: {text, chunk_index, token_count, char_count}.
        """
        chunk_size = chunk_size or settings.CHUNK_SIZE
        overlap = overlap if overlap is not None else settings.CHUNK_OVERLAP

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " ", ""],
        )

        raw_chunks = splitter.split_text(text)
        result: list[dict[str, Any]] = []

        for idx, chunk_text in enumerate(raw_chunks):
            stripped = chunk_text.strip()
            if not stripped:
                continue
            result.append(
                {
                    "text": stripped,
                    "chunk_index": idx,
                    "token_count": self.count_tokens(stripped),
                    "char_count": len(stripped),
                }
            )

        logger.debug("text_chunked", total_chunks=len(result), chunk_size=chunk_size)
        return result
