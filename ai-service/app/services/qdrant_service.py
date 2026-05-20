from __future__ import annotations

import uuid
from typing import Any

import structlog
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models as qmodels
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    HnswConfigDiff,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    ScoredPoint,
    VectorParams,
)

from app.core.config import settings

logger = structlog.get_logger(__name__)

VECTOR_SIZE = 1536  # text-embedding-3-small dimensions


class QdrantService:
    def __init__(self, client: AsyncQdrantClient) -> None:
        self._client = client

    # ── Collection management ───────────────────────────────

    async def ensure_collection(
        self,
        collection_name: str,
        vector_size: int = VECTOR_SIZE,
    ) -> None:
        """Create collection with HNSW index and payload indexes if it doesn't exist."""
        try:
            info = await self._client.get_collection(collection_name)
            logger.debug("collection_exists", collection=collection_name, vectors=info.vectors_count)
            return
        except Exception:
            pass  # Collection doesn't exist — create it

        await self._client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
                hnsw_config=HnswConfigDiff(
                    m=16,
                    ef_construct=100,
                    full_scan_threshold=10000,
                ),
            ),
        )
        logger.info("collection_created", collection=collection_name, vector_size=vector_size)

        # Create payload indexes for fast filtering
        payload_fields = {
            "org_id": PayloadSchemaType.KEYWORD,
            "job_id": PayloadSchemaType.KEYWORD,
            "candidate_id": PayloadSchemaType.KEYWORD,
            "chunk_type": PayloadSchemaType.KEYWORD,
            "resume_id": PayloadSchemaType.KEYWORD,
        }
        for field, schema_type in payload_fields.items():
            try:
                await self._client.create_payload_index(
                    collection_name=collection_name,
                    field_name=field,
                    field_schema=schema_type,
                )
            except Exception as exc:
                logger.warning("payload_index_creation_failed", field=field, error=str(exc))

        logger.info("payload_indexes_created", collection=collection_name)

    # ── CRUD ────────────────────────────────────────────────

    async def upsert_vectors(
        self,
        collection: str,
        points: list[PointStruct],
    ) -> None:
        """Upsert a batch of points into the collection."""
        await self._client.upsert(
            collection_name=collection,
            points=points,
            wait=True,
        )
        logger.debug("vectors_upserted", collection=collection, count=len(points))

    async def search_vectors(
        self,
        collection: str,
        query_vector: list[float],
        limit: int = 10,
        filters: dict[str, Any] | None = None,
        score_threshold: float = 0.0,
    ) -> list[ScoredPoint]:
        """Semantic vector search with optional metadata filtering."""
        qdrant_filter = self._build_filter(filters) if filters else None

        results = await self._client.search(
            collection_name=collection,
            query_vector=query_vector,
            limit=limit,
            query_filter=qdrant_filter,
            score_threshold=score_threshold,
            with_payload=True,
            with_vectors=False,
        )
        logger.debug("search_results", collection=collection, count=len(results))
        return results

    async def delete_by_candidate(self, collection: str, candidate_id: str) -> None:
        """Delete all vectors for a given candidate."""
        await self._client.delete(
            collection_name=collection,
            points_selector=qmodels.FilterSelector(
                filter=Filter(
                    must=[FieldCondition(key="candidate_id", match=MatchValue(value=candidate_id))]
                )
            ),
            wait=True,
        )
        logger.info("vectors_deleted_for_candidate", collection=collection, candidate_id=candidate_id)

    async def delete_collection(self, collection: str) -> None:
        await self._client.delete_collection(collection_name=collection)
        logger.info("collection_deleted", collection=collection)

    async def get_collection_info(self, collection: str) -> dict[str, Any]:
        try:
            info = await self._client.get_collection(collection)
            return {
                "name": collection,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception as exc:
            return {"name": collection, "error": str(exc)}

    # ── Hybrid / advanced search ────────────────────────────

    async def hybrid_search(
        self,
        collection: str,
        query_vector: list[float],
        filters: dict[str, Any] | None = None,
        limit: int = 10,
    ) -> list[ScoredPoint]:
        """
        Hybrid dense retrieval with candidate diversity.
        Fetches 2x results then merges/deduplicates by candidate_id.
        """
        raw_results = await self.search_vectors(
            collection=collection,
            query_vector=query_vector,
            limit=limit * 2,
            filters=filters,
            score_threshold=0.3,
        )

        # Deduplicate: keep best-scoring chunk per candidate
        seen_candidates: dict[str, ScoredPoint] = {}
        for point in raw_results:
            cid = (point.payload or {}).get("candidate_id", str(point.id))
            if cid not in seen_candidates or point.score > seen_candidates[cid].score:
                seen_candidates[cid] = point

        return list(seen_candidates.values())[:limit]

    # ── Helpers ─────────────────────────────────────────────

    @staticmethod
    def _build_filter(filters: dict[str, Any]) -> Filter:
        """Build a Qdrant Filter from a simple key→value dict."""
        conditions: list[FieldCondition] = []
        for key, value in filters.items():
            if value is not None:
                conditions.append(FieldCondition(key=key, match=MatchValue(value=value)))
        return Filter(must=conditions) if conditions else Filter()

    @staticmethod
    def make_point_id() -> str:
        return str(uuid.uuid4())
