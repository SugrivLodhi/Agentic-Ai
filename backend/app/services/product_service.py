"""Product business logic layer."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductListResponse, ProductResponse
from app.services.ai.review_summary_service import ReviewSummaryService


class ProductService:
    def __init__(self) -> None:
        self._repo = ProductRepository()
        self._review_summary = ReviewSummaryService()

    async def list_products(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 50,
        category_slug: str | None = None,
        search: str | None = None,
        include_review_summary: bool = False,
    ) -> ProductListResponse:
        products, total = await self._repo.get_all(
            session, skip=skip, limit=limit, category_slug=category_slug, search=search
        )
        items = []
        for product in products:
            response = ProductResponse.model_validate(product)
            if include_review_summary and product.reviews:
                response.review_summary = self._review_summary.summarize(product.reviews)
            items.append(response)
        return ProductListResponse(total=total, items=items)

    async def get_product(
        self, session: AsyncSession, product_id: int, include_review_summary: bool = True
    ) -> ProductResponse | None:
        product = await self._repo.get_by_id(session, product_id)
        if not product:
            return None
        response = ProductResponse.model_validate(product)
        if include_review_summary and product.reviews:
            response.review_summary = self._review_summary.summarize(product.reviews)
        return response

    async def create_product(self, session: AsyncSession, payload: ProductCreate) -> ProductResponse:
        product = await self._repo.create(session, payload.model_dump())
        await session.refresh(product, ["category", "reviews"])
        return ProductResponse.model_validate(product)
