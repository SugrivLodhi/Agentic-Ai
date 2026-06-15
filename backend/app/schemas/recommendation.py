from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.models.product import Product

class SearchRequest(BaseModel):
    query: str = Field(..., example="Beginner guitar under 10000 for Bollywood songs")

class SearchResponseItem(BaseModel):
    product: Product = Field(..., description="The matching product object")
    score: float = Field(..., description="The combined ranking score")
    reason: str = Field(..., description="AI explanation of why this product fits the query")

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the sender: 'user' or 'assistant'")
    content: str = Field(..., description="Text content of the message")

class ChatRequest(BaseModel):
    message: str = Field(..., example="I want to start learning guitar.")
    history: List[ChatMessage] = Field(default=[], description="Previous conversation history")

class ChatResponse(BaseModel):
    reply: str = Field(..., description="Assistant's textual response")
    recommended_products: List[SearchResponseItem] = Field(default=[], description="List of recommended products matching user intent")

class UserPreferences(BaseModel):
    genre: str = Field(..., example="Bollywood")
    skill_level: str = Field(..., example="Beginner")
    budget: float = Field(..., example=10000.0)

class RecommendRequest(BaseModel):
    user_preferences: UserPreferences
