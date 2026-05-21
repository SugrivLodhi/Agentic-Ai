"""Semantic search schemas."""

from pydantic import BaseModel, Field

from app.schemas.product import ProductResponse


class SemanticSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)


class SemanticSearchResult(BaseModel):
    product: ProductResponse
    score: float
    matched_snippet: str


class SemanticSearchResponse(BaseModel):
    query: str
    results: list[SemanticSearchResult]
