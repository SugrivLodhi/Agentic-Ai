from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_current_org_admin, get_db
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.usage_tracking import UsageTracking
from app.models.user import User
from app.repositories.organization_repository import OrganizationRepository
from app.schemas.common import SuccessResponse
from app.schemas.subscription import (
    SubscriptionResponse,
    SubscriptionUpgradeRequest,
    UsageFeatureStat,
    UsageResponse,
)

router = APIRouter(tags=["Subscriptions"])

PLAN_LIMITS: dict[SubscriptionPlan, tuple[int, int, int]] = {
    SubscriptionPlan.free: (5, 3, 100),
    SubscriptionPlan.starter: (10, 10, 500),
    SubscriptionPlan.professional: (25, 50, 2000),
    SubscriptionPlan.enterprise: (100, 500, 99_999),
}


async def _get_subscription_or_404(org_id: UUID, db: AsyncSession) -> Subscription:
    result = await db.execute(
        select(Subscription).where(Subscription.organization_id == org_id)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No subscription found for this organisation",
        )
    return sub


def _check_org_access(current_user: User, org_id: UUID) -> None:
    if not current_user.is_superuser and current_user.organization_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )


@router.get(
    "/organizations/{org_id}/subscription",
    response_model=SubscriptionResponse,
    summary="Get current subscription details",
)
async def get_subscription(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Subscription:
    _check_org_access(current_user, org_id)
    return await _get_subscription_or_404(org_id, db)


@router.post(
    "/organizations/{org_id}/subscription/upgrade",
    response_model=SuccessResponse,
    summary="Upgrade or change subscription plan",
)
async def upgrade_subscription(
    org_id: UUID,
    body: SubscriptionUpgradeRequest,
    current_user: Annotated[User, Depends(get_current_org_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    _check_org_access(current_user, org_id)
    subscription = await _get_subscription_or_404(org_id, db)

    if subscription.plan == body.plan:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Already on the {body.plan.value} plan",
        )

    # In production this integrates with Stripe before updating the DB record.
    subscription.plan = body.plan
    subscription.status = SubscriptionStatus.active
    db.add(subscription)

    org_repo = OrganizationRepository(db)
    org = await org_repo.get_or_404(org_id)
    max_members, max_jobs, max_candidates = PLAN_LIMITS[body.plan]
    org.plan_type = body.plan  # type: ignore[assignment]
    org.max_members = max_members
    org.max_jobs = max_jobs
    org.max_candidates = max_candidates
    db.add(org)

    # Notify the owner (non-blocking)
    try:
        from app.services.email_service import email_service

        email_service.send_subscription_updated(
            to_email=current_user.email,
            full_name=current_user.full_name,
            org_name=org.name,
            new_plan=body.plan.value,
        )
    except Exception:
        pass

    return SuccessResponse(message=f"Subscription upgraded to {body.plan.value}")


@router.post(
    "/organizations/{org_id}/subscription/cancel",
    response_model=SuccessResponse,
    summary="Cancel subscription at period end",
)
async def cancel_subscription(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_org_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    _check_org_access(current_user, org_id)
    subscription = await _get_subscription_or_404(org_id, db)
    subscription.cancel_at_period_end = True
    db.add(subscription)
    return SuccessResponse(
        message="Subscription will be cancelled at the end of the billing period"
    )


@router.get(
    "/organizations/{org_id}/usage",
    response_model=UsageResponse,
    summary="Get feature usage statistics for the current organisation",
)
async def get_usage(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UsageResponse:
    _check_org_access(current_user, org_id)

    stmt = (
        select(
            UsageTracking.feature,
            func.count(UsageTracking.id).label("count"),
            func.sum(UsageTracking.tokens_used).label("total_tokens"),
            func.sum(UsageTracking.cost_usd).label("total_cost"),
        )
        .where(UsageTracking.organization_id == org_id)
        .group_by(UsageTracking.feature)
    )
    result = await db.execute(stmt)
    rows = result.all()

    return UsageResponse(
        organization_id=org_id,
        usage=[
            UsageFeatureStat(
                feature=str(row.feature),
                count=int(row.count),
                total_tokens=int(row.total_tokens or 0),
                total_cost_usd=float(row.total_cost or 0),
            )
            for row in rows
        ],
    )
