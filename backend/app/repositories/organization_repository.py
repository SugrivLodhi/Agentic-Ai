from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select

from app.models.candidate import Candidate, CandidateStatus
from app.models.job import Job, JobStatus
from app.models.organization import Organization, PlanType
from app.models.user import User
from app.repositories.base import BaseRepository
from app.schemas.organization import OrganizationCreate, OrganizationUpdate


class OrganizationRepository(
    BaseRepository[Organization, OrganizationCreate, OrganizationUpdate]
):
    def __init__(self, db) -> None:
        super().__init__(Organization, db)

    async def get_by_slug(self, slug: str) -> Organization | None:
        stmt = select(Organization).where(
            Organization.slug == slug,
            Organization.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def slug_exists(self, slug: str) -> bool:
        stmt = select(
            select(Organization)
            .where(Organization.slug == slug)
            .exists()
        )
        result = await self.db.execute(stmt)
        return bool(result.scalar())

    async def get_with_stats(self, org_id: UUID) -> dict:
        # Total jobs
        total_jobs_stmt = select(func.count()).select_from(Job).where(
            Job.organization_id == org_id,
            Job.is_deleted == False,  # noqa: E712
        )
        active_jobs_stmt = select(func.count()).select_from(Job).where(
            Job.organization_id == org_id,
            Job.status == JobStatus.active,
            Job.is_deleted == False,  # noqa: E712
        )
        total_candidates_stmt = select(func.count()).select_from(Candidate).where(
            Candidate.organization_id == org_id,
            Candidate.is_deleted == False,  # noqa: E712
        )
        hired_stmt = select(func.count()).select_from(Candidate).where(
            Candidate.organization_id == org_id,
            Candidate.status == CandidateStatus.hired,
            Candidate.is_deleted == False,  # noqa: E712
        )
        members_stmt = select(func.count()).select_from(User).where(
            User.organization_id == org_id,
            User.is_deleted == False,  # noqa: E712
        )

        total_jobs = (await self.db.execute(total_jobs_stmt)).scalar_one()
        active_jobs = (await self.db.execute(active_jobs_stmt)).scalar_one()
        total_candidates = (await self.db.execute(total_candidates_stmt)).scalar_one()
        hired = (await self.db.execute(hired_stmt)).scalar_one()
        members = (await self.db.execute(members_stmt)).scalar_one()

        return {
            "total_jobs": total_jobs,
            "active_jobs": active_jobs,
            "total_candidates": total_candidates,
            "hired_candidates": hired,
            "total_members": members,
        }

    async def update_plan(self, org_id: UUID, plan: PlanType) -> Organization:
        org = await self.get_or_404(org_id)
        org.plan_type = plan
        self.db.add(org)
        await self.db.flush()
        await self.db.refresh(org)
        return org
