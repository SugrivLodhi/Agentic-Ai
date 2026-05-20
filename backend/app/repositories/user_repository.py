from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select, update

from app.models.user import User
from app.repositories.base import BaseRepository
from app.schemas.user import UserCreate, UserUpdate


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    def __init__(self, db) -> None:
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(
            User.email == email.lower(),
            User.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_organization(
        self,
        org_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[User]:
        stmt = (
            select(User)
            .where(
                User.organization_id == org_id,
                User.is_deleted == False,  # noqa: E712
            )
            .offset(skip)
            .limit(limit)
            .order_by(User.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_active_users_count(self, org_id: UUID) -> int:
        stmt = select(func.count()).select_from(User).where(
            User.organization_id == org_id,
            User.is_active == True,  # noqa: E712
            User.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def update_last_login(self, user_id: UUID) -> None:
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=datetime.now(timezone.utc))
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def update_refresh_token(self, user_id: UUID, token_hash: str | None) -> None:
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(refresh_token_hash=token_hash)
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def count_by_organization(self, org_id: UUID) -> int:
        stmt = select(func.count()).select_from(User).where(
            User.organization_id == org_id,
            User.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()
