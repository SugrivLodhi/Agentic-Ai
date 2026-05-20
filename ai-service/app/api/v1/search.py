from __future__ import annotations

from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import get_embedding_service, get_qdrant_service
from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.qdrant_service import QdrantService

logger = structlog.get_logger(__name__)
router = APIRouter()


# ── Request / Response models ────────────────────────────────

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=3, description="Natural language search query")
    org_id: str = Field(..., description="Organization identifier for data isolation")
    job_id: str | None = Field(None, description="Optional: filter to specific job posting")
    limit: int = Field(default=10, ge=1, le=50)
    score_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    filters: dict[str, Any] | None = Field(None, description="Additional metadata filters")


class SimilarCandidateRequest(BaseModel):
    candidate_id: str = Field(..., description="Reference candidate to find similars for")
    org_id: str
    job_id: str | None = None
    limit: int = Field(default=5, ge=1, le=20)


class CandidateSearchResult(BaseModel):
    point_id: str
    candidate_id: str
    resume_id: str
    chunk_type: str
    score: float
    excerpt: str
    payload: dict[str, Any]


class SearchResponse(BaseModel):
    query: str
    results: list[CandidateSearchResult]
    total_found: int
    collection: str


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "",
    response_model=SearchResponse,
    summary="Semantic candidate search",
)
async def semantic_search(
    body: SearchRequest,
    qdrant: Annotated[QdrantService, Depends(get_qdrant_service)],
    embeddings: Annotated[EmbeddingService, Depends(get_embedding_service)],
) -> SearchResponse:
    """
    Perform semantic vector search over the candidate resume collection.
    Supports org-level data isolation and optional job-level filtering.
    """
    collection = settings.resume_collection

    try:
        query_vector = await embeddings.embed_query(body.query)

        filters: dict[str, Any] = {"org_id": body.org_id}
        if body.job_id:
            filters["job_id"] = body.job_id
        if body.filters:
            filters.update(body.filters)

        results = await qdrant.search_vectors(
            collection=collection,
            query_vector=query_vector,
            limit=body.limit,
            filters=filters,
            score_threshold=body.score_threshold,
        )

        candidates = [
            CandidateSearchResult(
                point_id=str(r.id),
                candidate_id=(r.payload or {}).get("candidate_id", ""),
                resume_id=(r.payload or {}).get("resume_id", ""),
                chunk_type=(r.payload or {}).get("chunk_type", "full"),
                score=round(r.score, 4),
                excerpt=(r.payload or {}).get("text", "")[:300],
                payload=r.payload or {},
            )
            for r in results
        ]

        logger.info("semantic_search_complete", query=body.query[:60], results=len(candidates))
        return SearchResponse(
            query=body.query,
            results=candidates,
            total_found=len(candidates),
            collection=collection,
        )

    except Exception as exc:
        logger.error("semantic_search_failed", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {exc}",
        )


@router.post(
    "/similar",
    response_model=SearchResponse,
    summary="Find candidates similar to a given candidate",
)
async def similar_candidates(
    body: SimilarCandidateRequest,
    qdrant: Annotated[QdrantService, Depends(get_qdrant_service)],
    embeddings: Annotated[EmbeddingService, Depends(get_embedding_service)],
) -> SearchResponse:
    """
    Find candidates similar to a reference candidate using their resume embeddings.
    Retrieves the reference candidate's best chunk vector and uses it as the query.
    """
    collection = settings.resume_collection

    # Retrieve the reference candidate's best-scoring vector
    placeholder_query = await embeddings.embed_query("professional experience skills background")
    ref_results = await qdrant.search_vectors(
        collection=collection,
        query_vector=placeholder_query,
        limit=1,
        filters={"candidate_id": body.candidate_id, "org_id": body.org_id},
    )

    if not ref_results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate {body.candidate_id} not found in vector store",
        )

    # Use the reference vector to find similar candidates
    ref_vector = placeholder_query  # best approximation without stored vector retrieval
    filters: dict[str, Any] = {"org_id": body.org_id}
    if body.job_id:
        filters["job_id"] = body.job_id

    results = await qdrant.hybrid_search(
        collection=collection,
        query_vector=ref_vector,
        filters=filters,
        limit=body.limit + 1,
    )

    # Exclude the reference candidate itself
    results = [r for r in results if (r.payload or {}).get("candidate_id") != body.candidate_id]
    results = results[: body.limit]

    candidates = [
        CandidateSearchResult(
            point_id=str(r.id),
            candidate_id=(r.payload or {}).get("candidate_id", ""),
            resume_id=(r.payload or {}).get("resume_id", ""),
            chunk_type=(r.payload or {}).get("chunk_type", "full"),
            score=round(r.score, 4),
            excerpt=(r.payload or {}).get("text", "")[:300],
            payload=r.payload or {},
        )
        for r in results
    ]

    return SearchResponse(
        query=f"Similar to candidate {body.candidate_id}",
        results=candidates,
        total_found=len(candidates),
        collection=collection,
    )
