from __future__ import annotations

import re
from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
    hash_password,
    verify_password,
    verify_purpose_token,
)
from app.models.organization import Organization, PlanType
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.user import User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    RegisterRequest,
    TokenResponse,
    UserInTokenResponse,
)
from app.core.config import settings

logger = get_logger(__name__)


def _slugify(name: str) -> str:
    slug = name.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    slug = slug.strip("-")
    return slug[:100]


def _build_token_response(user: User) -> TokenResponse:
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role.value,
        "organization_id": str(user.organization_id) if user.organization_id else None,
    }
    access_token = create_access_token(payload)
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_seconds,
        user=UserInTokenResponse.model_validate(user),
    )


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.org_repo = OrganizationRepository(db)

    async def register(self, data: RegisterRequest) -> TokenResponse:
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists",
            )

        base_slug = _slugify(data.org_name)
        slug = base_slug
        counter = 1
        while await self.org_repo.slug_exists(slug):
            slug = f"{base_slug}-{counter}"
            counter += 1

        org = Organization(
            name=data.org_name,
            slug=slug,
            plan_type=PlanType.free,
            max_members=5,
            max_jobs=3,
            max_candidates=100,
            is_active=True,
        )
        self.db.add(org)
        await self.db.flush()

        user = User(
            email=data.email.lower(),
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=UserRole.org_admin,
            organization_id=org.id,
            is_active=True,
            is_verified=False,
        )
        self.db.add(user)
        await self.db.flush()

        org.owner_id = user.id
        self.db.add(org)

        subscription = Subscription(
            organization_id=org.id,
            plan=SubscriptionPlan.free,
            status=SubscriptionStatus.active,
        )
        self.db.add(subscription)
        await self.db.flush()
        await self.db.refresh(user)

        logger.info(
            "auth.registered",
            user_id=str(user.id),
            org_id=str(org.id),
            email=user.email,
        )

        return _build_token_response(user)

    async def login(self, email: str, password: str) -> TokenResponse:
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated",
            )

        await self.user_repo.update_last_login(user.id)
        logger.info("auth.login", user_id=str(user.id), email=user.email)
        return _build_token_response(user)

    async def refresh_tokens(self, refresh_token: str) -> TokenResponse:
        from app.core.security import decode_token

        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        user = await self.user_repo.get(UUID(user_id))
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        return _build_token_response(user)

    async def logout(self, user_id: UUID) -> None:
        await self.user_repo.update_refresh_token(user_id, None)
        logger.info("auth.logout", user_id=str(user_id))

    async def get_current_user(self, token: str) -> User:
        from app.core.security import decode_token

        payload = decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
        user = await self.user_repo.get(UUID(user_id))
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )
        return user

    async def verify_email(self, token: str) -> bool:
        email = verify_purpose_token(token, "email_verification")
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        if user.is_verified:
            return True
        user.is_verified = True
        user.email_verified_at = datetime.now(timezone.utc)
        self.db.add(user)
        await self.db.flush()
        logger.info("auth.email_verified", user_id=str(user.id))
        return True

    async def request_password_reset(self, email: str) -> None:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return
        token = create_password_reset_token(email)
        logger.info(
            "auth.password_reset_requested",
            user_id=str(user.id),
            token_preview=token[:10],
        )

    async def reset_password(self, token: str, new_password: str) -> bool:
        email = verify_purpose_token(token, "password_reset")
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        user.hashed_password = hash_password(new_password)
        user.refresh_token_hash = None
        self.db.add(user)
        await self.db.flush()
        logger.info("auth.password_reset", user_id=str(user.id))
        return True

    async def change_password(
        self,
        user_id: UUID,
        old_password: str,
        new_password: str,
    ) -> bool:
        user = await self.user_repo.get_or_404(user_id)
        if not verify_password(old_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )
        user.hashed_password = hash_password(new_password)
        self.db.add(user)
        await self.db.flush()
        logger.info("auth.password_changed", user_id=str(user_id))
        return True
