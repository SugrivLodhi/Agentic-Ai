"""Product comparison schemas."""

from pydantic import BaseModel, Field

from app.schemas.product import ProductResponse


class CompareRequest(BaseModel):
    product_id_a: int
    product_id_b: int
    language: str = "en"


class SpecComparisonRow(BaseModel):
    key: str
    value_a: str
    value_b: str
    winner: str | None = None


class CompareResponse(BaseModel):
    product_a: ProductResponse
    product_b: ProductResponse
    spec_comparison: list[SpecComparisonRow]
    ai_summary: str
