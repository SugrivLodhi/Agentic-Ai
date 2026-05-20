from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db, get_pagination
from app.models.job import JobStatus, JobType
from app.models.user import User
from app.schemas.common import PaginatedResponse, PaginationParams, SuccessResponse
from app.schemas.job import (
    JobCreate,
    JobFilters,
    JobListResponse,
    JobResponse,
    JobStats,
    JobStatusUpdate,
    JobUpdate,
)
from app.services.job_service import JobService

router = APIRouter(tags=["Jobs"])


@router.get(
    "/organizations/{org_id}/jobs",
    response_model=PaginatedResponse[JobListResponse],
    summary="List all jobs for an organization",
)
async def list_jobs(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: Annotated[PaginationParams, Depends(get_pagination)],
    status: JobStatus | None = Query(default=None),
    job_type: JobType | None = Query(default=None),
    location: str | None = Query(default=None),
    department: str | None = Query(default=None),
    remote_friendly: bool | None = Query(default=None),
    search: str | None = Query(default=None),
) -> PaginatedResponse[JobListResponse]:
    filters = JobFilters(
        status=status,
        job_type=job_type,
        location=location,
        department=department,
        remote_friendly=remote_friendly,
        search=search,
    )
    service = JobService(db)
    return await service.list_jobs(org_id, filters, pagination)


@router.post(
    "/organizations/{org_id}/jobs",
    response_model=JobResponse,
    status_code=201,
    summary="Create a new job posting",
)
async def create_job(
    org_id: UUID,
    data: JobCreate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JobResponse:
    service = JobService(db)
    return await service.create_job(data, org_id, current_user.id)


@router.get(
    "/organizations/{org_id}/jobs/{job_id}",
    response_model=JobResponse,
    summary="Get a specific job posting",
)
async def get_job(
    org_id: UUID,
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JobResponse:
    service = JobService(db)
    return await service.get_job(job_id, org_id)


@router.put(
    "/organizations/{org_id}/jobs/{job_id}",
    response_model=JobResponse,
    summary="Update a job posting",
)
async def update_job(
    org_id: UUID,
    job_id: UUID,
    data: JobUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JobResponse:
    service = JobService(db)
    return await service.update_job(job_id, data, org_id, current_user)


@router.delete(
    "/organizations/{org_id}/jobs/{job_id}",
    response_model=SuccessResponse,
    summary="Delete a job posting",
)
async def delete_job(
    org_id: UUID,
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = JobService(db)
    await service.delete_job(job_id, org_id, current_user)
    return SuccessResponse(message="Job deleted successfully")


@router.put(
    "/organizations/{org_id}/jobs/{job_id}/status",
    response_model=JobResponse,
    summary="Change a job's status (e.g. activate, pause, close)",
)
async def change_job_status(
    org_id: UUID,
    job_id: UUID,
    data: JobStatusUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JobResponse:
    service = JobService(db)
    return await service.change_job_status(job_id, data.status, org_id, current_user)


@router.get(
    "/organizations/{org_id}/jobs/{job_id}/stats",
    response_model=JobStats,
    summary="Get statistics for a job posting",
)
async def get_job_stats(
    org_id: UUID,
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JobStats:
    service = JobService(db)
    return await service.get_job_stats(job_id, org_id)
