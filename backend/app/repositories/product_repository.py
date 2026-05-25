"""Product repository — database access for products."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.product import Product


class ProductRepository:
    async def get_all(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 50,
        category_slug: str | None = None,
        search: str | None = None,
    ) -> tuple[list[Product], int]:
        query = select(Product).options(
            selectinload(Product.category),
            selectinload(Product.reviews),
        )

        if category_slug:
            query = query.join(Product.category).where(Product.category.has(slug=category_slug))

        if search:
            pattern = f"%{search.lower()}%"
            query = query.where(
                func.lower(Product.name).like(pattern)
                | func.lower(Product.brand).like(pattern)
                | func.lower(Product.description).like(pattern)
            )

        count_query = select(func.count()).select_from(query.order_by(None).subquery())
        total = (await session.execute(count_query)).scalar_one()

        result = await session.execute(query.order_by(Product.id).offset(skip).limit(limit))
        return list(result.scalars().unique().all()), total

    async def get_by_id(self, session: AsyncSession, product_id: int) -> Product | None:
        result = await session.execute(
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.reviews))
            .where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_by_ids(self, session: AsyncSession, product_ids: list[int]) -> list[Product]:
        if not product_ids:
            return []
        result = await session.execute(
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.reviews))
            .where(Product.id.in_(product_ids))
        )
        return list(result.scalars().unique().all())

    async def create(self, session: AsyncSession, product_data: dict) -> Product:
        product = Product(**product_data)
        session.add(product)
        await session.flush()
        await session.refresh(product, attribute_names=["category"])
        return product

    async def get_all_for_embedding(self, session: AsyncSession) -> list[Product]:
        result = await session.execute(
            select(Product).options(selectinload(Product.category), selectinload(Product.reviews))
        )
        return list(result.scalars().unique().all())
