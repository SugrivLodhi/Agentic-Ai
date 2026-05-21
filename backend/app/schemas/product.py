"""Product-related Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str | None = None


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author: str
    rating: float
    title: str
    content: str
    created_at: datetime


class ProductBase(BaseModel):
    name: str
    category_id: int
    brand: str
    price: float = Field(gt=0)
    description: str
    specs: dict
    audio_url: str
    model_3d_url: str
    images: list[str]
    tags: list[str]
    rating: float = Field(ge=0, le=5, default=4.0)
    stock: int = Field(ge=0, default=10)


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    category: CategoryResponse | None = None
    reviews: list[ReviewResponse] = []
    review_summary: str | None = None


class ProductListResponse(BaseModel):
    total: int
    items: list[ProductResponse]
