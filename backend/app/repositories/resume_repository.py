from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, update

from app.models.resume import EmbeddingStatus, Resume, ResumeStatus
from app.repositories.base import BaseRepository
from app.schemas.resume import ResumeResponse, ResumeUploadResponse


class ResumeRepository(BaseRepository[Resume, dict, dict]):
    def __init__(self, db) -> None:
        super().__init__(Resume, db)

    async def get_by_candidate(self, candidate_id: UUID) -> list[Resume]:
        stmt = select(Resume).where(
            Resume.candidate_id == candidate_id,
            Resume.is_deleted == False,  # noqa: E712
        ).order_by(Resume.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_by_candidate(self, candidate_id: UUID) -> Resume | None:
        stmt = (
            select(Resume)
            .where(
                Resume.candidate_id == candidate_id,
                Resume.is_deleted == False,  # noqa: E712
            )
            .order_by(Resume.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_processing_status(
        self,
        resume_id: UUID,
        status: ResumeStatus,
        error: str | None = None,
    ) -> None:
        values: dict = {"status": status}
        if error is not None:
            values["processing_error"] = error
        if status == ResumeStatus.processed:
            values["processed_at"] = datetime.now(timezone.utc)
        stmt = update(Resume).where(Resume.id == resume_id).values(**values)
        await self.db.execute(stmt)
        await self.db.flush()

    async def update_parsed_data(
        self,
        resume_id: UUID,
        raw_text: str,
        parsed_data: dict,
    ) -> None:
        stmt = (
            update(Resume)
            .where(Resume.id == resume_id)
            .values(
                raw_text=raw_text,
                parsed_data=parsed_data,
                status=ResumeStatus.processed,
                processed_at=datetime.now(timezone.utc),
            )
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def update_embedding_status(
        self,
        resume_id: UUID,
        status: EmbeddingStatus,
        chunk_count: int = 0,
    ) -> None:
        stmt = (
            update(Resume)
            .where(Resume.id == resume_id)
            .values(embedding_status=status, chunk_count=chunk_count)
        )
        await self.db.execute(stmt)
        await self.db.flush()

    async def get_by_org_and_id(
        self, org_id: UUID, resume_id: UUID
    ) -> Resume | None:
        stmt = select(Resume).where(
            Resume.id == resume_id,
            Resume.organization_id == org_id,
            Resume.is_deleted == False,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
