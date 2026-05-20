from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.candidate import Candidate, CandidateStatus
from app.models.job import Job, JobStatus
from app.models.user import User, UserRole
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.job_repository import JobRepository
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.job import (
    JobCreate,
    JobFilters,
    JobListResponse,
    JobResponse,
    JobStats,
    JobUpdate,
)

logger = get_logger(__name__)


class JobService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.job_repo = JobRepository(db)
        self.candidate_repo = CandidateRepository(db)

    def _check_write_permission(self, user: User) -> None:
        if user.role == UserRole.viewer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Viewers cannot modify jobs",
            )

    async def create_job(
        self,
        data: JobCreate,
        org_id: UUID,
        user_id: UUID,
    ) -> JobResponse:
        self._check_write_permission(
            await self._get_user_or_raise(user_id)
        )
        job = Job(
            **data.model_dump(),
            organization_id=org_id,
            created_by=user_id,
            status=JobStatus.draft,
        )
        self.db.add(job)
        await self.db.flush()
        await self.db.refresh(job)
        logger.info("job.created", job_id=str(job.id), org_id=str(org_id))
        return JobResponse.model_validate(job)

    async def get_job(self, job_id: UUID, org_id: UUID) -> JobResponse:
        job = await self._get_job_in_org(job_id, org_id)
        return JobResponse.model_validate(job)

    async def update_job(
        self,
        job_id: UUID,
        data: JobUpdate,
        org_id: UUID,
        user: User,
    ) -> JobResponse:
        self._check_write_permission(user)
        job = await self._get_job_in_org(job_id, org_id)
        updated = await self.job_repo.update(job, data)
        logger.info("job.updated", job_id=str(job_id), org_id=str(org_id))
        return JobResponse.model_validate(updated)

    async def delete_job(self, job_id: UUID, org_id: UUID, user: User) -> bool:
        self._check_write_permission(user)
        job = await self._get_job_in_org(job_id, org_id)
        result = await self.job_repo.delete(job_id, soft=True)
        logger.info("job.deleted", job_id=str(job_id), org_id=str(org_id))
        return result

    async def list_jobs(
        self,
        org_id: UUID,
        filters: JobFilters,
        pagination: PaginationParams,
    ) -> PaginatedResponse[JobListResponse]:
        jobs = await self.job_repo.get_by_organization(
            org_id,
            filters=filters,
            skip=pagination.offset,
            limit=pagination.limit,
        )
        total = await self.job_repo.count_by_organization(org_id, filters=filters)
        items = [JobListResponse.model_validate(j) for j in jobs]
        return PaginatedResponse.create(items, total, pagination)

    async def change_job_status(
        self,
        job_id: UUID,
        new_status: JobStatus,
        org_id: UUID,
        user: User,
    ) -> JobResponse:
        self._check_write_permission(user)
        job = await self._get_job_in_org(job_id, org_id)
        job.status = new_status
        self.db.add(job)
        await self.db.flush()
        await self.db.refresh(job)
        logger.info(
            "job.status_changed",
            job_id=str(job_id),
            new_status=new_status.value,
        )
        return JobResponse.model_validate(job)

    async def get_job_stats(self, job_id: UUID, org_id: UUID) -> JobStats:
        from sqlalchemy import func, select

        await self._get_job_in_org(job_id, org_id)

        counts: dict[str, int] = {}
        for s in CandidateStatus:
            stmt = (
                __import__("sqlalchemy", fromlist=["select"])
                .select(func.count())
                .select_from(Candidate)
                .where(
                    Candidate.job_id == job_id,
                    Candidate.status == s,
                    Candidate.is_deleted == False,  # noqa: E712
                )
            )
            result = await self.db.execute(stmt)
            counts[s.value] = result.scalar_one()

        avg_stmt = (
            __import__("sqlalchemy", fromlist=["select"])
            .select(func.avg(Candidate.ai_score))
            .select_from(Candidate)
            .where(
                Candidate.job_id == job_id,
                Candidate.ai_score.is_not(None),
                Candidate.is_deleted == False,  # noqa: E712
            )
        )
        avg_result = await self.db.execute(avg_stmt)
        avg_score = avg_result.scalar_one_or_none()

        total = sum(counts.values())
        return JobStats(
            total_candidates=total,
            screened=counts.get("screening", 0),
            shortlisted=counts.get("shortlisted", 0),
            interviewed=counts.get("interview", 0),
            offered=counts.get("offered", 0),
            hired=counts.get("hired", 0),
            rejected=counts.get("rejected", 0),
            avg_ai_score=float(avg_score) if avg_score else None,
        )

    async def _get_job_in_org(self, job_id: UUID, org_id: UUID) -> Job:
        job = await self.job_repo.get_by_org_and_id(org_id, job_id)
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )
        return job

    async def _get_user_or_raise(self, user_id: UUID) -> User:
        from app.repositories.user_repository import UserRepository

        repo = UserRepository(self.db)
        return await repo.get_or_404(user_id)
