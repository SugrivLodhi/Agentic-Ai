"""Semantic product search service."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductResponse
from app.schemas.search import SemanticSearchRequest, SemanticSearchResponse, SemanticSearchResult
from app.services.ai.qdrant_service import QdrantService


class SearchService:
    def __init__(self) -> None:
        self._qdrant = QdrantService()
        self._product_repo = ProductRepository()

    async def semantic_search(
        self, session: AsyncSession, request: SemanticSearchRequest
    ) -> SemanticSearchResponse:
        hits = self._qdrant.search(request.query, limit=request.limit * 2)

        # Deduplicate by product_id, keep best score
        best_hits: dict[int, dict] = {}
        for hit in hits:
            pid = hit["product_id"]
            if pid not in best_hits or hit["score"] > best_hits[pid]["score"]:
                best_hits[pid] = hit

        sorted_hits = sorted(best_hits.values(), key=lambda h: h["score"], reverse=True)[: request.limit]

        product_ids = [h["product_id"] for h in sorted_hits]
        products = await self._product_repo.get_by_ids(session, product_ids)
        product_map = {p.id: p for p in products}

        results = []
        for hit in sorted_hits:
            product = product_map.get(hit["product_id"])
            if product:
                results.append(
                    SemanticSearchResult(
                        product=ProductResponse.model_validate(product),
                        score=round(hit["score"], 4),
                        matched_snippet=hit["text"][:300],
                    )
                )

        return SemanticSearchResponse(query=request.query, results=results)
