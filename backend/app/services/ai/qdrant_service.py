"""Qdrant vector store management."""

import uuid
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.embedding import ProductEmbedding
from app.models.product import Product
from app.services.ai.embedding_service import EmbeddingService


class QdrantService:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._embedding = EmbeddingService()
        self._client = QdrantClient(
            url=self._settings.qdrant_url,
            api_key=self._settings.qdrant_api_key or None,
            timeout=120,
        )
        self._collection = self._settings.qdrant_collection

    def ensure_collection(self) -> None:
        collections = [c.name for c in self._client.get_collections().collections]
        if self._collection not in collections:
            self._client.create_collection(
                collection_name=self._collection,
                vectors_config=qmodels.VectorParams(
                    size=self._embedding.dimension,
                    distance=qmodels.Distance.COSINE,
                ),
            )

    def _build_chunks(self, product: Product) -> list[dict[str, Any]]:
        chunks: list[dict[str, Any]] = []

        chunks.append(
            {
                "chunk_type": "description",
                "text": f"{product.name} by {product.brand}. {product.description}",
            }
        )

        specs_text = " ".join(f"{k}: {v}" for k, v in product.specs.items())
        chunks.append(
            {
                "chunk_type": "specs",
                "text": f"{product.name} specifications — {specs_text}",
            }
        )

        tags_text = ", ".join(product.tags)
        chunks.append(
            {
                "chunk_type": "tags",
                "text": f"{product.name} tags: {tags_text}. Category: {product.category.name if product.category else 'unknown'}",
            }
        )

        for review in product.reviews:
            chunks.append(
                {
                    "chunk_type": "reviews",
                    "text": f"Review for {product.name}: {review.title}. {review.content} Rating: {review.rating}/5",
                }
            )

        return chunks

    async def index_product(self, session: AsyncSession, product: Product) -> None:
        self.ensure_collection()
        chunks = self._build_chunks(product)
        texts = [c["text"] for c in chunks]
        vectors = self._embedding.embed_documents(texts)

        points = []
        for chunk, vector in zip(chunks, vectors):
            point_id = str(uuid.uuid4())
            points.append(
                qmodels.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={
                        "product_id": product.id,
                        "product_name": product.name,
                        "chunk_type": chunk["chunk_type"],
                        "text": chunk["text"],
                        "price": product.price,
                        "brand": product.brand,
                        "category": product.category.name if product.category else "",
                        "tags": product.tags,
                    },
                )
            )
            session.add(
                ProductEmbedding(
                    product_id=product.id,
                    chunk_type=chunk["chunk_type"],
                    chunk_text=chunk["text"],
                    qdrant_point_id=point_id,
                )
            )

        self._client.upsert(collection_name=self._collection, points=points)

    async def index_all_products(self, session: AsyncSession, products: list[Product]) -> None:
        # Clear existing collection for clean re-index
        self.ensure_collection()
        self._client.delete_collection(self._collection)
        self.ensure_collection()

        for product in products:
            await self.index_product(session, product)

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        self.ensure_collection()
        vector = self._embedding.embed_query(query)
        results = self._client.search(
            collection_name=self._collection,
            query_vector=vector,
            limit=limit,
        )
        return [
            {
                "score": hit.score,
                "product_id": hit.payload.get("product_id"),
                "product_name": hit.payload.get("product_name"),
                "chunk_type": hit.payload.get("chunk_type"),
                "text": hit.payload.get("text"),
            }
            for hit in results
        ]

    async def delete_product_embeddings(self, session: AsyncSession, product_id: int) -> None:
        result = await session.execute(
            select(ProductEmbedding).where(ProductEmbedding.product_id == product_id)
        )
        embeddings = result.scalars().all()
        if embeddings:
            point_ids = [e.qdrant_point_id for e in embeddings]
            self._client.delete(
                collection_name=self._collection,
                points_selector=qmodels.PointIdsList(points=point_ids),
            )
