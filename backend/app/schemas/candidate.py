from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.candidate import CandidateSource, CandidateStatus


class CandidateCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = None
    source: CandidateSource = CandidateSource.manual
    skills: list[str] = Field(default_factory=list)
    experience_years: float | None = Field(default=None, ge=0)
    education_level: str | None = None
    current_title: str | None = None
    current_company: str | None = None
    location: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    notes: str | None = None


class CandidateUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = None
    skills: list[str] | None = None
    experience_years: float | None = None
    education_level: str | None = None
    current_title: str | None = None
    current_company: str | None = None
    location: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    notes: str | None = None


class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    first_name: str
    last_name: str
    email: str
    phone: str | None
    organization_id: UUID
    job_id: UUID | None
    status: CandidateStatus
    source: CandidateSource
    ai_score: float | None
    ai_score_explanation: str | None
    skills: list[str]
    experience_years: float | None
    education_level: str | None
    current_title: str | None
    current_company: str | None
    location: str | None
    linkedin_url: str | None
    github_url: str | None
    portfolio_url: str | None
    notes: str | None
    screened_at: datetime | None
    last_activity_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CandidateListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    first_name: str
    last_name: str
    email: str
    status: CandidateStatus
    ai_score: float | None
    current_title: str | None
    location: str | None
    created_at: datetime


class CandidateFilters(BaseModel):
    status: CandidateStatus | None = None
    source: CandidateSource | None = None
    min_score: float | None = Field(default=None, ge=0, le=100)
    max_score: float | None = Field(default=None, ge=0, le=100)
    skills: list[str] | None = None
    search: str | None = None


class CandidateStatusUpdate(BaseModel):
    status: CandidateStatus


class BulkStatusUpdate(BaseModel):
    candidate_ids: list[UUID] = Field(min_length=1, max_length=100)
    status: CandidateStatus


class AIScoreResponse(BaseModel):
    candidate_id: UUID
    ai_score: float | None
    ai_score_explanation: str | None
    screened_at: datetime | None
