from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import Any

import httpx
import redis.asyncio as aioredis
import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from qdrant_client import AsyncQdrantClient

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging

logger = structlog.get_logger(__name__)


# ── Application state container ────────────────────────────
class AppState:
    qdrant_client: AsyncQdrantClient | None = None
    redis_client: aioredis.Redis | None = None
    http_client: httpx.AsyncClient | None = None


app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(settings.LOG_LEVEL)
    logger.info("ai_service_starting", environment=settings.ENVIRONMENT)

    # Qdrant
    app_state.qdrant_client = AsyncQdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY or None,
        timeout=30,
    )
    logger.info("qdrant_client_initialized", url=settings.QDRANT_URL)

    # Redis
    app_state.redis_client = await aioredis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20,
    )
    logger.info("redis_client_initialized", url=settings.REDIS_URL)

    # Shared HTTP client for backend callbacks
    app_state.http_client = httpx.AsyncClient(
        base_url=settings.MAIN_BACKEND_URL,
        timeout=httpx.Timeout(30.0),
        headers={"Content-Type": "application/json"},
    )
    logger.info("http_client_initialized", backend_url=settings.MAIN_BACKEND_URL)

    # Store on app for dependency injection
    app.state.qdrant_client = app_state.qdrant_client
    app.state.redis_client = app_state.redis_client
    app.state.http_client = app_state.http_client

    logger.info("ai_service_ready")
    yield

    logger.info("ai_service_shutting_down")
    if app_state.http_client:
        await app_state.http_client.aclose()
    if app_state.redis_client:
        await app_state.redis_client.aclose()
    if app_state.qdrant_client:
        await app_state.qdrant_client.close()
    logger.info("ai_service_stopped")


# ── FastAPI app ─────────────────────────────────────────────
app = FastAPI(
    title="AI Recruitment Screening Service",
    description="LangChain-powered RAG microservice for resume ingestion, semantic search, candidate ranking, and interview generation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ── CORS ────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ───────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round(elapsed_ms, 2),
    )
    return response


# ── Health check ────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check(request: Request) -> dict[str, Any]:
    checks: dict[str, str] = {}
    overall = "healthy"

    # Qdrant
    try:
        client: AsyncQdrantClient = request.app.state.qdrant_client
        await client.get_collections()
        checks["qdrant"] = "ok"
    except Exception as exc:
        checks["qdrant"] = f"error: {exc}"
        overall = "degraded"

    # Redis
    try:
        redis: aioredis.Redis = request.app.state.redis_client
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as exc:
        checks["redis"] = f"error: {exc}"
        overall = "degraded"

    # OpenAI reachability (lightweight)
    try:
        async with httpx.AsyncClient(timeout=5, verify=False) as c:
            resp = await c.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"})
        checks["openai"] = "ok" if resp.status_code == 200 else f"http_{resp.status_code}"
    except Exception as exc:
        checks["openai"] = f"error: {exc}"
        overall = "degraded"

    return {
        "status": overall,
        "service": "ai-service",
        "version": "1.0.0",
        "checks": checks,
    }


# ── Global error handlers ────────────────────────────────────
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("unhandled_exception", path=request.url.path, error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )


# ── API router ───────────────────────────────────────────────
app.include_router(api_router, prefix="/api/v1")
