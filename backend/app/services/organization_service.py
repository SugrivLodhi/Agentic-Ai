from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.security import hash_password
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.user_repository import UserRepository
from app.schemas.organization import (
    OrganizationResponse,
    OrganizationStats,
    OrganizationUpdate,
)
from app.schemas.user import UserListResponse, UserResponse

logger = get_logger(__name__)


class OrganizationService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.org_repo = OrganizationRepository(db)
        self.user_repo = UserRepository(db)

    def _check_admin(self, current_user: User) -> None:
        if current_user.role not in (UserRole.org_admin, UserRole.super_admin):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

    def _check_tenant(self, org_id: UUID, current_user: User) -> None:
        if current_user.is_superuser:
            return
        if current_user.organization_id != org_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access to this organization is not allowed",
            )

    async def get_organization(
        self, org_id: UUID, current_user: User
    ) -> OrganizationResponse:
        self._check_tenant(org_id, current_user)
        org = await self.org_repo.get_or_404(org_id)
        return OrganizationResponse.model_validate(org)

    async def update_organization(
        self,
        org_id: UUID,
        data: OrganizationUpdate,
        current_user: User,
    ) -> OrganizationResponse:
        self._check_tenant(org_id, current_user)
        self._check_admin(current_user)

        org = await self.org_repo.get_or_404(org_id)
        updated = await self.org_repo.update(org, data)
        logger.info("org.updated", org_id=str(org_id), user_id=str(current_user.id))
        return OrganizationResponse.model_validate(updated)

    async def get_organization_stats(self, org_id: UUID, current_user: User) -> OrganizationStats:
        self._check_tenant(org_id, current_user)
        org = await self.org_repo.get_or_404(org_id)
        raw = await self.org_repo.get_with_stats(org_id)
        return OrganizationStats(
            total_jobs=raw["total_jobs"],
            active_jobs=raw["active_jobs"],
            total_candidates=raw["total_candidates"],
            hired_candidates=raw["hired_candidates"],
            total_members=raw["total_members"],
            plan_type=org.plan_type,
        )

    async def invite_member(
        self,
        org_id: UUID,
        email: str,
        role: UserRole,
        full_name: str,
        invited_by: User,
    ) -> None:
        self._check_tenant(org_id, current_user=invited_by)
        self._check_admin(invited_by)

        org = await self.org_repo.get_or_404(org_id)
        current_count = await self.user_repo.count_by_organization(org_id)
        if current_count >= org.max_members:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Member limit ({org.max_members}) reached for your plan",
            )

        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

        import secrets

        temp_password = secrets.token_urlsafe(16)
        user = User(
            email=email.lower(),
            full_name=full_name,
            hashed_password=hash_password(temp_password),
            role=role,
            organization_id=org_id,
            is_active=True,
            is_verified=False,
        )
        self.db.add(user)
        await self.db.flush()
        logger.info(
            "org.member_invited",
            org_id=str(org_id),
            email=email,
            role=role.value,
            invited_by=str(invited_by.id),
        )

    async def remove_member(
        self,
        org_id: UUID,
        user_id: UUID,
        removed_by: User,
    ) -> None:
        self._check_tenant(org_id, current_user=removed_by)
        self._check_admin(removed_by)

        user = await self.user_repo.get_or_404(user_id)
        if user.organization_id != org_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in this organization",
            )
        if user.id == removed_by.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove yourself",
            )

        await self.user_repo.delete(user_id, soft=True)
        logger.info(
            "org.member_removed",
            org_id=str(org_id),
            user_id=str(user_id),
            removed_by=str(removed_by.id),
        )

    async def get_members(
        self, org_id: UUID, current_user: User, skip: int = 0, limit: int = 20
    ) -> list[UserListResponse]:
        self._check_tenant(org_id, current_user)
        users = await self.user_repo.get_by_organization(org_id, skip=skip, limit=limit)
        return [UserListResponse.model_validate(u) for u in users]

    async def update_member_role(
        self,
        org_id: UUID,
        user_id: UUID,
        role: UserRole,
        updated_by: User,
    ) -> UserResponse:
        self._check_tenant(org_id, current_user=updated_by)
        self._check_admin(updated_by)

        user = await self.user_repo.get_or_404(user_id)
        if user.organization_id != org_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in this organization",
            )

        user.role = role
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        logger.info(
            "org.member_role_updated",
            org_id=str(org_id),
            user_id=str(user_id),
            new_role=role.value,
        )
        return UserResponse.model_validate(user)
