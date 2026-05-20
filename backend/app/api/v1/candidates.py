from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db, get_pagination
from app.models.candidate import CandidateSource, CandidateStatus
from app.models.user import User
from app.schemas.candidate import (
    AIScoreResponse,
    BulkStatusUpdate,
    CandidateCreate,
    CandidateFilters,
    CandidateListResponse,
    CandidateResponse,
    CandidateStatusUpdate,
    CandidateUpdate,
)
from app.schemas.common import PaginatedResponse, PaginationParams, SuccessResponse
from app.services.candidate_service import CandidateService

router = APIRouter(tags=["Candidates"])


@router.get(
    "/organizations/{org_id}/candidates",
    response_model=PaginatedResponse[CandidateListResponse],
    summary="List all candidates for an organization",
)
async def list_org_candidates(
    org_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: Annotated[PaginationParams, Depends(get_pagination)],
    cand_status: CandidateStatus | None = Query(default=None, alias="status"),
    source: CandidateSource | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0, le=100),
    max_score: float | None = Query(default=None, ge=0, le=100),
    search: str | None = Query(default=None),
) -> PaginatedResponse[CandidateListResponse]:
    filters = CandidateFilters(
        status=cand_status,
        source=source,
        min_score=min_score,
        max_score=max_score,
        search=search,
    )
    service = CandidateService(db)
    return await service.list_candidates(org_id, None, filters, pagination)


@router.get(
    "/organizations/{org_id}/jobs/{job_id}/candidates",
    response_model=PaginatedResponse[CandidateListResponse],
    summary="List candidates for a specific job",
)
async def list_job_candidates(
    org_id: UUID,
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: Annotated[PaginationParams, Depends(get_pagination)],
    cand_status: CandidateStatus | None = Query(default=None, alias="status"),
    min_score: float | None = Query(default=None, ge=0, le=100),
    max_score: float | None = Query(default=None, ge=0, le=100),
    search: str | None = Query(default=None),
) -> PaginatedResponse[CandidateListResponse]:
    filters = CandidateFilters(
        status=cand_status,
        min_score=min_score,
        max_score=max_score,
        search=search,
    )
    service = CandidateService(db)
    return await service.list_candidates(org_id, job_id, filters, pagination)


@router.post(
    "/organizations/{org_id}/jobs/{job_id}/candidates",
    response_model=CandidateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new candidate for a job",
)
async def create_candidate(
    org_id: UUID,
    job_id: UUID,
    data: CandidateCreate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.create_candidate(data, org_id, job_id, current_user)


@router.get(
    "/organizations/{org_id}/candidates/{candidate_id}",
    response_model=CandidateResponse,
    summary="Get a candidate's full profile",
)
async def get_candidate(
    org_id: UUID,
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.get_candidate(candidate_id, org_id)


@router.put(
    "/organizations/{org_id}/candidates/{candidate_id}",
    response_model=CandidateResponse,
    summary="Update a candidate's profile",
)
async def update_candidate(
    org_id: UUID,
    candidate_id: UUID,
    data: CandidateUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.update_candidate(candidate_id, data, org_id, current_user)


@router.delete(
    "/organizations/{org_id}/candidates/{candidate_id}",
    response_model=SuccessResponse,
    summary="Delete a candidate",
)
async def delete_candidate(
    org_id: UUID,
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = CandidateService(db)
    await service.delete_candidate(candidate_id, org_id, current_user)
    return SuccessResponse(message="Candidate deleted successfully")


@router.put(
    "/organizations/{org_id}/candidates/{candidate_id}/status",
    response_model=CandidateResponse,
    summary="Update a candidate's status",
)
async def update_candidate_status(
    org_id: UUID,
    candidate_id: UUID,
    data: CandidateStatusUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.update_status(candidate_id, data.status, org_id, current_user)


@router.post(
    "/organizations/{org_id}/candidates/bulk-status",
    response_model=SuccessResponse,
    summary="Bulk update status for multiple candidates",
)
async def bulk_status_update(
    org_id: UUID,
    data: BulkStatusUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = CandidateService(db)
    count = await service.bulk_status_update(
        data.candidate_ids, data.status, org_id, current_user
    )
    return SuccessResponse(message=f"Updated {count} candidates to '{data.status.value}'")


@router.get(
    "/organizations/{org_id}/candidates/{candidate_id}/ai-score",
    response_model=AIScoreResponse,
    summary="Get AI screening score for a candidate",
)
async def get_ai_score(
    org_id: UUID,
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AIScoreResponse:
    service = CandidateService(db)
    return await service.get_ai_score(candidate_id, org_id)
