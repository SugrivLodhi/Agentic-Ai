"""AI-powered API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.compare import CompareRequest, CompareResponse
from app.schemas.recommend import RecommendRequest, RecommendResponse
from app.schemas.search import SemanticSearchRequest, SemanticSearchResponse
from app.services.ai.chat_service import ChatService
from app.services.ai.compare_service import CompareService
from app.services.ai.recommend_service import RecommendService
from app.services.ai.search_service import SearchService

router = APIRouter(tags=["AI"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    session: AsyncSession = Depends(get_db),
) -> ChatResponse:
    service = ChatService()
    return await service.chat(session, request)


@router.post("/semantic-search", response_model=SemanticSearchResponse)
async def semantic_search(
    request: SemanticSearchRequest,
    session: AsyncSession = Depends(get_db),
) -> SemanticSearchResponse:
    service = SearchService()
    return await service.semantic_search(session, request)


@router.post("/compare", response_model=CompareResponse)
async def compare_products(
    request: CompareRequest,
    session: AsyncSession = Depends(get_db),
) -> CompareResponse:
    service = CompareService()
    try:
        return await service.compare(session, request)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/recommend", response_model=RecommendResponse)
async def recommend_products(
    request: RecommendRequest,
    session: AsyncSession = Depends(get_db),
) -> RecommendResponse:
    service = RecommendService()
    return await service.recommend(session, request)
