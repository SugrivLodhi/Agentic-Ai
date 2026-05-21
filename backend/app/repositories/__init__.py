"""Data access layer — repository pattern."""

from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository

__all__ = ["ProductRepository", "CategoryRepository", "ReviewRepository"]
