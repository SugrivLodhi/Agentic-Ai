"""Recommendation assistant schemas."""

from pydantic import BaseModel, Field

from app.schemas.product import ProductResponse


class RecommendRequest(BaseModel):
    budget: float = Field(gt=0, description="Maximum budget in INR")
    skill_level: str = Field(description="beginner, intermediate, or advanced")
    music_genre: str = Field(min_length=1, max_length=200)
    language: str = "en"


class RecommendResponse(BaseModel):
    recommendations: list[ProductResponse]
    reasoning: str
