from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.job import JobStatus, JobType


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str | None = None
    requirements: str | None = None
    job_type: JobType = JobType.full_time
    location: str | None = None
    department: str | None = None
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    currency: str = Field(default="USD", max_length=3)
    required_experience_years: float | None = Field(default=None, ge=0)
    education_level: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    nice_to_have_skills: list[str] = Field(default_factory=list)
    remote_friendly: bool = False
    application_deadline: date | None = None


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    requirements: str | None = None
    job_type: JobType | None = None
    location: str | None = None
    department: str | None = None
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    currency: str | None = None
    required_experience_years: float | None = None
    education_level: str | None = None
    required_skills: list[str] | None = None
    nice_to_have_skills: list[str] | None = None
    remote_friendly: bool | None = None
    application_deadline: date | None = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    requirements: str | None
    organization_id: UUID
    created_by: UUID
    status: JobStatus
    job_type: JobType
    location: str | None
    department: str | None
    salary_min: float | None
    salary_max: float | None
    currency: str
    required_experience_years: float | None
    education_level: str | None
    required_skills: list[str]
    nice_to_have_skills: list[str]
    remote_friendly: bool
    application_deadline: date | None
    total_candidates: int
    total_screened: int
    qdrant_collection_id: str | None
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    status: JobStatus
    job_type: JobType
    location: str | None
    department: str | None
    remote_friendly: bool
    total_candidates: int
    total_screened: int
    created_at: datetime


class JobFilters(BaseModel):
    status: JobStatus | None = None
    job_type: JobType | None = None
    location: str | None = None
    department: str | None = None
    remote_friendly: bool | None = None
    search: str | None = None


class JobStatusUpdate(BaseModel):
    status: JobStatus


class JobStats(BaseModel):
    total_candidates: int = 0
    screened: int = 0
    shortlisted: int = 0
    interviewed: int = 0
    offered: int = 0
    hired: int = 0
    rejected: int = 0
    avg_ai_score: float | None = None
