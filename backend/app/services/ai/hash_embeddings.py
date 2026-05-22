"""Deterministic hash-based embeddings — offline fallback when OpenAI/HuggingFace unavailable."""

import hashlib
import math

from langchain_core.embeddings import Embeddings


class HashEmbeddings(Embeddings):
    """Lightweight fallback: maps text to a normalized vector via SHA-256."""

    def __init__(self, dimension: int = 384) -> None:
        self.dimension = dimension

    def _embed(self, text: str) -> list[float]:
        vec = []
        seed = text
        while len(vec) < self.dimension:
            digest = hashlib.sha256(seed.encode()).digest()
            for i in range(0, len(digest), 4):
                if len(vec) >= self.dimension:
                    break
                chunk = int.from_bytes(digest[i : i + 4], "big")
                vec.append((chunk / 2**32) * 2 - 1)  # normalize to [-1, 1]
            seed = digest.hex()
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)
