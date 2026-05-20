from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select, update

from app.models.job import Job, JobStatus
from app.repositories.base import BaseRepository
from app.schemas.job import JobCreate, JobFilters, JobUpdate


class JobRepository(BaseRepository[Job, JobCreate, JobUpdate]):
    def __init__(self, db) -> None:
        super().__init__(Job, db)

    async def get_by_organization(
        self,
        org_id: UUID,
        filters: JobFilters | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Job]:
        stmt = select(Job).where(
            Job.organization_id == org_id,
            Job.is_deleted == False,  # noqa: E712
        )

        if filters:
            if filters.status is not None:
                stmt = stmt.where(Job.status == filters.status)
            if filters.job_type is not None:
                stmt = stmt.where(Job.job_type == filters.job_type)
            if filters.location:
                stmt = stmt.where(Job.location.ilike(f"%{filters.location}%"))
            if filters.department:
                stmt = stmt.where(Job.department.ilike(f"%{filters.department}%"))
            if filters.remote_friendly is not None:
                stmt = stmt.where(Job.remote_friendly == filters.remote_friendly)
            if filters.search:
                stmt = stmt.where(Job.title.ilike(f"%{filters.search}%"))

        stmt = stmt.offset(skip).limit(limit).order_by(Job.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def count_by_organization(
        self,
        org_id: UUID,
        filters: JobFilters | None = None,
    ) -> int:
        stmt = select(func.count()).select_from(Job).where(
            Job.organization_id == org_id,
            Job.is_deleted == False,  # noqa: E712
        )
        if filters:
            if filters.status is not None:
                stmt = stmt.where(Job.status == filters.status)
            if filters.job_type is not None:
                stmt = stmt.where(Job.job_type == filters.job_type)
            if filters.remote_friendly is not None:
                stmt = stmt.where(Job.remote_friendly == filters.remote_friendly)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_active_jobs(self, org_id: UUID) -> list[Job]:
        stmt = select(Job).where(
            Job.organization_id == org_id,
            Job.status == JobStatus.active,
            Job.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def increment_candidate_count(self, job_id: UUID) -> None:
        stmt = (
            update(Job)
            .where(Job.id == job_id)
            .values(total_candidates=Job.total_candidates + 1)
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def get_by_org_and_id(self, org_id: UUID, job_id: UUID) -> Job | None:
        stmt = select(Job).where(
            Job.id == job_id,
            Job.organization_id == org_id,
            Job.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
