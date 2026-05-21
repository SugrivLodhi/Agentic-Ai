"""Chatbot request/response schemas."""

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(description="user or assistant")
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatMessage] = []
    language: str = "en"


class ChatSource(BaseModel):
    product_id: int
    product_name: str
    chunk_type: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource] = []
