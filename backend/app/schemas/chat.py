"""Chatbot request/response schemas."""

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(description="user or assistant")
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatMessage] = []
    language: str = "en"
    product_id: int | None = Field(default=None, description="Product the user is currently viewing")
    context_product_ids: list[int] = Field(
        default_factory=list,
        description="Other product IDs for compare / recently viewed context",
    )


class ChatSource(BaseModel):
    product_id: int
    product_name: str
    chunk_type: str
    snippet: str
    price: float | None = None
    rating: float | None = None
    brand: str | None = None
    image: str | None = None
    category: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource] = []
