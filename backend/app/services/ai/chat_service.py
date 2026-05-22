"""AI chatbot service."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.chat import ChatRequest, ChatResponse, ChatSource
from app.services.ai.rag_service import RAGService


class ChatService:
    def __init__(self) -> None:
        self._rag = RAGService()

    async def chat(self, session: AsyncSession, request: ChatRequest) -> ChatResponse:
        answer, sources = await self._rag.ask(
            session,
            request.message,
            history=request.history,
            language=request.language,
            product_id=request.product_id,
            context_product_ids=request.context_product_ids,
        )
        return ChatResponse(
            answer=answer,
            sources=[ChatSource(**s) for s in sources],
        )
