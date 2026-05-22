"""FastAPI application entry point."""

import os

from app.config import get_settings

# Configure SSL before any OpenAI/tiktoken network calls
_settings = get_settings()
if not _settings.ssl_verify:
    import ssl

    ssl._create_default_https_context = ssl._create_unverified_context  # noqa: S501
else:
    import certifi

    os.environ.setdefault("SSL_CERT_FILE", certifi.where())
    os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.config import get_settings
from app.services.cache_service import CacheService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    cache = CacheService()
    await cache.connect()
    app.state.cache = cache
    yield
    await cache.disconnect()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="AI-powered 3D musical instrument eCommerce platform",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "app": settings.app_name, "version": settings.app_version}

    static_dir = Path(__file__).resolve().parent.parent / "static"
    static_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    app.include_router(api_router)
    return app


app = create_app()
