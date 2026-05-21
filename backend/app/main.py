"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

    app.include_router(api_router)
    return app


app = create_app()
