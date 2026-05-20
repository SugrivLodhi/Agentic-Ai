from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.models.user import User
from app.schemas.resume import (
    PresignedUrlResponse,
    ResumeProcessingStatus,
    ResumeResponse,
    ResumeUploadResponse,
)
from app.schemas.common import SuccessResponse
from app.services.resume_service import ResumeService

router = APIRouter(tags=["Resumes"])


@router.post(
    "/organizations/{org_id}/candidates/{candidate_id}/resume",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a resume file for a candidate",
)
async def upload_resume(
    org_id: UUID,
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(..., description="Resume file (PDF or Word)"),
) -> ResumeUploadResponse:
    service = ResumeService(db)
    return await service.upload_resume(file, candidate_id, org_id, current_user)


@router.get(
    "/organizations/{org_id}/candidates/{candidate_id}/resume",
    response_model=ResumeResponse,
    summary="Get the latest resume for a candidate",
)
async def get_candidate_resume(
    org_id: UUID,
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResumeResponse:
    from app.repositories.resume_repository import ResumeRepository
    from fastapi import HTTPException

    repo = ResumeRepository(db)
    resume = await repo.get_latest_by_candidate(candidate_id)
    if not resume or resume.organization_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume found for this candidate",
        )
    return ResumeResponse.model_validate(resume)


@router.get(
    "/organizations/{org_id}/resumes/{resume_id}/status",
    response_model=ResumeProcessingStatus,
    summary="Get the processing status of a resume",
)
async def get_resume_status(
    org_id: UUID,
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResumeProcessingStatus:
    service = ResumeService(db)
    return await service.get_processing_status(resume_id, org_id)


@router.post(
    "/organizations/{org_id}/resumes/{resume_id}/retry",
    response_model=SuccessResponse,
    summary="Retry processing for a failed resume",
)
async def retry_resume(
    org_id: UUID,
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = ResumeService(db)
    await service.retry_processing(resume_id, org_id, current_user)
    return SuccessResponse(message="Resume re-queued for processing")


@router.delete(
    "/organizations/{org_id}/resumes/{resume_id}",
    response_model=SuccessResponse,
    summary="Delete a resume (removes from storage and database)",
)
async def delete_resume(
    org_id: UUID,
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SuccessResponse:
    service = ResumeService(db)
    await service.delete_resume(resume_id, org_id, current_user)
    return SuccessResponse(message="Resume deleted successfully")


@router.get(
    "/organizations/{org_id}/resumes/{resume_id}/download-url",
    response_model=PresignedUrlResponse,
    summary="Get a temporary download URL for a resume file",
)
async def get_download_url(
    org_id: UUID,
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PresignedUrlResponse:
    service = ResumeService(db)
    return await service.get_download_url(resume_id, org_id)
