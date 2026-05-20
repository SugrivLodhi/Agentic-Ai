from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.candidate import Candidate, CandidateStatus
from app.models.user import User, UserRole
from app.repositories.candidate_repository import CandidateRepository
from app.schemas.candidate import (
    AIScoreResponse,
    CandidateCreate,
    CandidateFilters,
    CandidateListResponse,
    CandidateResponse,
    CandidateUpdate,
)
from app.schemas.common import PaginatedResponse, PaginationParams

logger = get_logger(__name__)


class CandidateService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = CandidateRepository(db)

    def _check_write_permission(self, user: User) -> None:
        if user.role == UserRole.viewer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Viewers cannot modify candidates",
            )

    async def create_candidate(
        self,
        data: CandidateCreate,
        org_id: UUID,
        job_id: UUID,
        current_user: User,
    ) -> CandidateResponse:
        self._check_write_permission(current_user)

        candidate = Candidate(
            **data.model_dump(),
            organization_id=org_id,
            job_id=job_id,
        )
        self.db.add(candidate)
        await self.db.flush()
        await self.db.refresh(candidate)

        # Increment job candidate counter
        from app.repositories.job_repository import JobRepository

        job_repo = JobRepository(self.db)
        await job_repo.increment_candidate_count(job_id)

        logger.info(
            "candidate.created",
            candidate_id=str(candidate.id),
            job_id=str(job_id),
            org_id=str(org_id),
        )
        return CandidateResponse.model_validate(candidate)

    async def get_candidate(self, candidate_id: UUID, org_id: UUID) -> CandidateResponse:
        candidate = await self._get_in_org(candidate_id, org_id)
        return CandidateResponse.model_validate(candidate)

    async def update_candidate(
        self,
        candidate_id: UUID,
        data: CandidateUpdate,
        org_id: UUID,
        current_user: User,
    ) -> CandidateResponse:
        self._check_write_permission(current_user)
        candidate = await self._get_in_org(candidate_id, org_id)
        updated = await self.repo.update(candidate, data)
        logger.info("candidate.updated", candidate_id=str(candidate_id))
        return CandidateResponse.model_validate(updated)

    async def list_candidates(
        self,
        org_id: UUID,
        job_id: UUID | None,
        filters: CandidateFilters,
        pagination: PaginationParams,
    ) -> PaginatedResponse[CandidateListResponse]:
        if job_id:
            items_raw = await self.repo.get_by_job(
                job_id,
                filters=filters,
                skip=pagination.offset,
                limit=pagination.limit,
            )
            total = await self.repo.count_by_job(job_id, filters=filters)
        else:
            items_raw = await self.repo.get_by_organization(
                org_id,
                filters=filters,
                skip=pagination.offset,
                limit=pagination.limit,
            )
            total = await self.repo.count_by_organization(org_id, filters=filters)

        items = [CandidateListResponse.model_validate(c) for c in items_raw]
        return PaginatedResponse.create(items, total, pagination)

    async def update_status(
        self,
        candidate_id: UUID,
        new_status: CandidateStatus,
        org_id: UUID,
        current_user: User,
    ) -> CandidateResponse:
        self._check_write_permission(current_user)
        candidate = await self._get_in_org(candidate_id, org_id)
        await self.repo.update_status(candidate_id, new_status)
        await self.db.refresh(candidate)
        logger.info(
            "candidate.status_updated",
            candidate_id=str(candidate_id),
            status=new_status.value,
        )
        return CandidateResponse.model_validate(candidate)

    async def get_ai_score(
        self, candidate_id: UUID, org_id: UUID
    ) -> AIScoreResponse:
        candidate = await self._get_in_org(candidate_id, org_id)
        return AIScoreResponse(
            candidate_id=candidate.id,
            ai_score=candidate.ai_score,
            ai_score_explanation=candidate.ai_score_explanation,
            screened_at=candidate.screened_at,
        )

    async def bulk_status_update(
        self,
        candidate_ids: list[UUID],
        new_status: CandidateStatus,
        org_id: UUID,
        current_user: User,
    ) -> int:
        self._check_write_permission(current_user)
        updated = 0
        for cid in candidate_ids:
            candidate = await self.repo.get(cid)
            if candidate and candidate.organization_id == org_id:
                await self.repo.update_status(cid, new_status)
                updated += 1
        logger.info(
            "candidate.bulk_status_updated",
            org_id=str(org_id),
            count=updated,
            status=new_status.value,
        )
        return updated

    async def delete_candidate(
        self, candidate_id: UUID, org_id: UUID, current_user: User
    ) -> bool:
        self._check_write_permission(current_user)
        await self._get_in_org(candidate_id, org_id)
        result = await self.repo.delete(candidate_id, soft=True)
        logger.info("candidate.deleted", candidate_id=str(candidate_id))
        return result

    async def _get_in_org(self, candidate_id: UUID, org_id: UUID) -> Candidate:
        candidate = await self.repo.get(candidate_id)
        if not candidate or candidate.organization_id != org_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate not found",
            )
        return candidate
