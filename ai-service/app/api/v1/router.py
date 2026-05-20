from fastapi import APIRouter

from app.api.v1 import chat, ingestion, ranking, search

api_router = APIRouter()

api_router.include_router(ingestion.router, prefix="/ai/ingest", tags=["Ingestion"])
api_router.include_router(search.router, prefix="/ai/search", tags=["Search"])
api_router.include_router(ranking.router, prefix="/ai", tags=["Ranking & Interview"])
api_router.include_router(chat.router, prefix="/ai/chat", tags=["Chat / RAG"])
