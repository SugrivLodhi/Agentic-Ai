"""FastAPI dependency injection helpers."""

from app.config import Settings, get_settings
from app.services.cache_service import CacheService
from app.services.product_service import ProductService


def get_settings_dep() -> Settings:
    return get_settings()


def get_cache_service() -> CacheService:
    return CacheService()


def get_product_service() -> ProductService:
    return ProductService()
