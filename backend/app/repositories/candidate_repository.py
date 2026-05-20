from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select, update

from app.models.candidate import Candidate, CandidateStatus
from app.repositories.base import BaseRepository
from app.schemas.candidate import CandidateCreate, CandidateFilters, CandidateUpdate


class CandidateRepository(BaseRepository[Candidate, CandidateCreate, CandidateUpdate]):
    def __init__(self, db) -> None:
        super().__init__(Candidate, db)

    async def get_by_job(
        self,
        job_id: UUID,
        filters: CandidateFilters | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Candidate]:
        stmt = select(Candidate).where(
            Candidate.job_id == job_id,
            Candidate.is_deleted == False,  # noqa: E712
        )
        stmt = self._apply_filters(stmt, filters)
        stmt = stmt.offset(skip).limit(limit).order_by(
            Candidate.ai_score.desc().nulls_last(),
            Candidate.created_at.desc(),
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_organization(
        self,
        org_id: UUID,
        filters: CandidateFilters | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Candidate]:
        stmt = select(Candidate).where(
            Candidate.organization_id == org_id,
            Candidate.is_deleted == False,  # noqa: E712
        )
        stmt = self._apply_filters(stmt, filters)
        stmt = stmt.offset(skip).limit(limit).order_by(Candidate.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def count_by_job(
        self,
        job_id: UUID,
        filters: CandidateFilters | None = None,
    ) -> int:
        stmt = select(func.count()).select_from(Candidate).where(
            Candidate.job_id == job_id,
            Candidate.is_deleted == False,  # noqa: E712
        )
        stmt = self._apply_filters(stmt, filters)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def count_by_organization(
        self,
        org_id: UUID,
        filters: CandidateFilters | None = None,
    ) -> int:
        stmt = select(func.count()).select_from(Candidate).where(
            Candidate.organization_id == org_id,
            Candidate.is_deleted == False,  # noqa: E712
        )
        stmt = self._apply_filters(stmt, filters)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    def _apply_filters(self, stmt, filters: CandidateFilters | None):
        if not filters:
            return stmt
        if filters.status is not None:
            stmt = stmt.where(Candidate.status == filters.status)
        if filters.source is not None:
            stmt = stmt.where(Candidate.source == filters.source)
        if filters.min_score is not None:
            stmt = stmt.where(Candidate.ai_score >= filters.min_score)
        if filters.max_score is not None:
            stmt = stmt.where(Candidate.ai_score <= filters.max_score)
        if filters.search:
            term = f"%{filters.search}%"
            stmt = stmt.where(
                Candidate.first_name.ilike(term)
                | Candidate.last_name.ilike(term)
                | Candidate.email.ilike(term)
            )
        return stmt

    async def update_ai_score(
        self,
        candidate_id: UUID,
        score: float,
        explanation: str,
    ) -> None:
        stmt = (
            update(Candidate)
            .where(Candidate.id == candidate_id)
            .values(
                ai_score=score,
                ai_score_explanation=explanation,
                screened_at=datetime.now(timezone.utc),
                last_activity_at=datetime.now(timezone.utc),
            )
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def update_status(
        self,
        candidate_id: UUID,
        status: CandidateStatus,
    ) -> None:
        stmt = (
            update(Candidate)
            .where(Candidate.id == candidate_id)
            .values(
                status=status,
                last_activity_at=datetime.now(timezone.utc),
            )
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def get_top_candidates(
        self,
        job_id: UUID,
        limit: int = 10,
    ) -> list[Candidate]:
        stmt = (
            select(Candidate)
            .where(
                Candidate.job_id == job_id,
                Candidate.ai_score.is_not(None),
                Candidate.is_deleted == False,  # noqa: E712
            )
            .order_by(Candidate.ai_score.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
