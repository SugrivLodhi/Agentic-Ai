"""Category repository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category


class CategoryRepository:
    async def get_all(self, session: AsyncSession) -> list[Category]:
        result = await session.execute(select(Category).order_by(Category.name))
        return list(result.scalars().all())

    async def get_by_slug(self, session: AsyncSession, slug: str) -> Category | None:
        result = await session.execute(select(Category).where(Category.slug == slug))
        return result.scalar_one_or_none()

    async def create(self, session: AsyncSession, name: str, slug: str, description: str) -> Category:
        category = Category(name=name, slug=slug, description=description)
        session.add(category)
        await session.flush()
        return category
