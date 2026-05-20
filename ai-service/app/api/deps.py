from __future__ import annotations

from typing import Annotated

import httpx
import structlog
from fastapi import Depends, Request
from qdrant_client import AsyncQdrantClient

from app.pipelines.ingestion_pipeline import ResumeIngestionPipeline
from app.pipelines.interview_pipeline import InterviewQuestionPipeline
from app.pipelines.rag_pipeline import RAGPipeline
from app.pipelines.ranking_pipeline import CandidateRankingPipeline
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.qdrant_service import QdrantService
from app.services.resume_parser import ResumeParser
from app.services.storage_service import StorageService

logger = structlog.get_logger(__name__)


# ── Base clients from app state ──────────────────────────────

def get_qdrant_client(request: Request) -> AsyncQdrantClient:
    return request.app.state.qdrant_client


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


# ── Services ─────────────────────────────────────────────────

def get_qdrant_service(
    client: Annotated[AsyncQdrantClient, Depends(get_qdrant_client)],
) -> QdrantService:
    return QdrantService(client=client)


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


def get_llm_service() -> LLMService:
    return LLMService()


def get_storage_service() -> StorageService:
    return StorageService()


def get_resume_parser() -> ResumeParser:
    return ResumeParser()


# ── Pipelines ─────────────────────────────────────────────────

def get_ingestion_pipeline(
    qdrant_service: Annotated[QdrantService, Depends(get_qdrant_service)],
    embedding_service: Annotated[EmbeddingService, Depends(get_embedding_service)],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
    storage_service: Annotated[StorageService, Depends(get_storage_service)],
    resume_parser: Annotated[ResumeParser, Depends(get_resume_parser)],
    http_client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> ResumeIngestionPipeline:
    return ResumeIngestionPipeline(
        storage_service=storage_service,
        resume_parser=resume_parser,
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        http_client=http_client,
    )


def get_rag_pipeline(
    qdrant_service: Annotated[QdrantService, Depends(get_qdrant_service)],
    embedding_service: Annotated[EmbeddingService, Depends(get_embedding_service)],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
) -> RAGPipeline:
    return RAGPipeline(
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        llm_service=llm_service,
    )


def get_ranking_pipeline(
    qdrant_service: Annotated[QdrantService, Depends(get_qdrant_service)],
    embedding_service: Annotated[EmbeddingService, Depends(get_embedding_service)],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
) -> CandidateRankingPipeline:
    return CandidateRankingPipeline(
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        llm_service=llm_service,
    )


def get_interview_pipeline(
    qdrant_service: Annotated[QdrantService, Depends(get_qdrant_service)],
    embedding_service: Annotated[EmbeddingService, Depends(get_embedding_service)],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
) -> InterviewQuestionPipeline:
    return InterviewQuestionPipeline(
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        llm_service=llm_service,
    )
