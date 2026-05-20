from __future__ import annotations

import json
from typing import Annotated, AsyncGenerator

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.api.deps import get_rag_pipeline
from app.pipelines.rag_pipeline import RAGPipeline, RAGResponse

logger = structlog.get_logger(__name__)
router = APIRouter()


# ── Request / Response models ────────────────────────────────

class ConversationMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    org_id: str = Field(..., description="Organization for data isolation")
    job_id: str | None = Field(None, description="Optional job context filter")
    conversation_history: list[ConversationMessage] = Field(
        default_factory=list,
        max_length=20,
        description="Prior turns for context (last 20 max)",
    )


class SourceReference(BaseModel):
    point_id: str
    candidate_id: str
    resume_id: str
    chunk_type: str
    score: float
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceReference]
    confidence: float
    token_usage: dict[str, int]
    query_variations: list[str]


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "",
    response_model=ChatResponse,
    summary="RAG chat — non-streaming",
)
async def chat(
    body: ChatRequest,
    pipeline: Annotated[RAGPipeline, Depends(get_rag_pipeline)],
) -> ChatResponse:
    """
    Answer recruiter questions using Retrieval-Augmented Generation.
    Retrieves relevant candidate context from Qdrant and generates a grounded response.
    """
    try:
        history = [m.model_dump() for m in body.conversation_history]
        response: RAGResponse = await pipeline.query(
            question=body.message,
            org_id=body.org_id,
            job_id=body.job_id,
            conversation_history=history,
            stream=False,
        )

        sources = [
            SourceReference(
                point_id=s.get("point_id", ""),
                candidate_id=s.get("candidate_id", ""),
                resume_id=s.get("resume_id", ""),
                chunk_type=s.get("chunk_type", ""),
                score=s.get("score", 0.0),
                excerpt=s.get("excerpt", ""),
            )
            for s in response.sources
        ]

        return ChatResponse(
            answer=response.answer,
            sources=sources,
            confidence=response.confidence,
            token_usage=response.token_usage,
            query_variations=response.query_variations,
        )

    except Exception as exc:
        logger.error("rag_chat_failed", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat failed: {exc}",
        )


@router.post(
    "/stream",
    summary="RAG chat — SSE streaming",
    response_class=StreamingResponse,
)
async def chat_stream(
    body: ChatRequest,
    pipeline: Annotated[RAGPipeline, Depends(get_rag_pipeline)],
) -> StreamingResponse:
    """
    Stream the AI recruiter assistant response using Server-Sent Events.
    Each SSE event carries a text token delta.
    """
    history = [m.model_dump() for m in body.conversation_history]

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            async for token in pipeline.stream_query(
                question=body.message,
                org_id=body.org_id,
                job_id=body.job_id,
                conversation_history=history,
            ):
                payload = json.dumps({"delta": token, "done": False})
                yield f"data: {payload}\n\n"

            # Send terminal event
            yield f"data: {json.dumps({'delta': '', 'done': True})}\n\n"

        except Exception as exc:
            logger.error("rag_stream_failed", error=str(exc), exc_info=True)
            error_payload = json.dumps({"error": str(exc), "done": True})
            yield f"data: {error_payload}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
