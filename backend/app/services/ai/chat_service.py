"""AI chatbot service."""

from app.schemas.chat import ChatRequest, ChatResponse, ChatSource
from app.services.ai.rag_service import RAGService


class ChatService:
    def __init__(self) -> None:
        self._rag = RAGService()

    async def chat(self, request: ChatRequest) -> ChatResponse:
        answer, sources = await self._rag.ask(request.message, language=request.language)
        return ChatResponse(
            answer=answer,
            sources=[ChatSource(**s) for s in sources],
        )
