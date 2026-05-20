from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db, get_pagination
from app.models.user import User, UserRole
from app.schemas.common import MessageResponse, PaginationParams, SuccessResponse
from app.schemas.organization import OrganizationResponse, OrganizationStats, OrganizationUpdate
from app.schemas.user import InviteUserRequest, UserListResponse, UserResponse
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get(
    "/{org_id}",
    response_model=OrganizationResponse,
    summary="Get organization details",
)
async def get_organization(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    service = OrganizationService(db)
    return await service.get_organization(org_id, current_user)


@router.put(
    "/{org_id}",
    response_model=OrganizationResponse,
    summary="Update organization details",
)
async def update_organization(
    org_id: UUID,
    data: OrganizationUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    service = OrganizationService(db)
    return await service.update_organization(org_id, data, current_user)


@router.get(
    "/{org_id}/stats",
    response_model=OrganizationStats,
    summary="Get organization statistics",
)
async def get_organization_stats(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationStats:
    service = OrganizationService(db)
    return await service.get_organization_stats(org_id, current_user)


@router.get(
    "/{org_id}/members",
    response_model=list[UserListResponse],
    summary="List organization members",
)
async def get_members(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: Annotated[PaginationParams, Depends(get_pagination)],
) -> list[UserListResponse]:
    service = OrganizationService(db)
    return await service.get_members(
        org_id, current_user, skip=pagination.offset, limit=pagination.limit
    )


@router.post(
    "/{org_id}/members/invite",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Invite a new member to the organization",
)
async def invite_member(
    org_id: UUID,
    data: InviteUserRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MessageResponse:
    service = OrganizationService(db)
    await service.invite_member(
        org_id=org_id,
        email=data.email,
        role=data.role,
        full_name=data.full_name,
        invited_by=current_user,
    )
    return MessageResponse(message=f"Invitation sent to {data.email}")


@router.delete(
    "/{org_id}/members/{user_id}",
    response_model=SuccessResponse,
    summary="Remove a member from the organization",
)
async def remove_member(
    org_id: UUID,
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = OrganizationService(db)
    await service.remove_member(org_id, user_id, current_user)
    return SuccessResponse(message="Member removed successfully")


@router.put(
    "/{org_id}/members/{user_id}/role",
    response_model=UserResponse,
    summary="Update a member's role",
)
async def update_member_role(
    org_id: UUID,
    user_id: UUID,
    role: UserRole,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    service = OrganizationService(db)
    return await service.update_member_role(org_id, user_id, role, current_user)
