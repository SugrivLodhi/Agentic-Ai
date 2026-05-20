from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models.organization import PlanType


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    website: str | None = None
    industry: str | None = None


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    logo_url: str | None = None
    website: str | None = None
    industry: str | None = None


class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    description: str | None
    plan_type: PlanType
    max_members: int
    max_jobs: int
    max_candidates: int
    logo_url: str | None
    website: str | None
    industry: str | None
    is_active: bool
    is_verified: bool
    owner_id: UUID | None
    created_at: datetime
    updated_at: datetime


class OrganizationStats(BaseModel):
    total_jobs: int = 0
    active_jobs: int = 0
    total_candidates: int = 0
    screened_candidates: int = 0
    hired_candidates: int = 0
    total_members: int = 0
    resumes_processed: int = 0
    plan_type: PlanType = PlanType.free
    usage_this_month: int = 0
