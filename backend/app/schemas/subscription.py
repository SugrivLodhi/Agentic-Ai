from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.subscription import SubscriptionPlan, SubscriptionStatus


class SubscriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    plan: SubscriptionPlan
    status: SubscriptionStatus
    stripe_subscription_id: str | None = None
    stripe_customer_id: str | None = None
    current_period_start: datetime | None = None
    current_period_end: datetime | None = None
    cancel_at_period_end: bool = False
    trial_end: datetime | None = None


class SubscriptionUpgradeRequest(BaseModel):
    plan: SubscriptionPlan


class UsageFeatureStat(BaseModel):
    feature: str
    count: int
    total_tokens: int
    total_cost_usd: float


class UsageResponse(BaseModel):
    organization_id: UUID
    usage: list[UsageFeatureStat]
