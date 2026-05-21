"""Review repository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.review import ProductReview


class ReviewRepository:
    async def get_by_product_id(self, session: AsyncSession, product_id: int) -> list[ProductReview]:
        result = await session.execute(
            select(ProductReview)
            .where(ProductReview.product_id == product_id)
            .order_by(ProductReview.created_at.desc())
        )
        return list(result.scalars().all())

    async def create(self, session: AsyncSession, review_data: dict) -> ProductReview:
        review = ProductReview(**review_data)
        session.add(review)
        await session.flush()
        return review
