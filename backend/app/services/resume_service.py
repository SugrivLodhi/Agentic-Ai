from __future__ import annotations

import uuid
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.models.resume import EmbeddingStatus, Resume, ResumeStatus
from app.models.user import User
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume import (
    PresignedUrlResponse,
    ResumeProcessingStatus,
    ResumeResponse,
    ResumeUploadResponse,
)
from app.services.storage_service import storage_service

logger = get_logger(__name__)


class ResumeService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = ResumeRepository(db)

    async def upload_resume(
        self,
        file: UploadFile,
        candidate_id: UUID,
        org_id: UUID,
        current_user: User,
    ) -> ResumeUploadResponse:
        # Validate content type
        if file.content_type not in settings.ALLOWED_FILE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"File type '{file.content_type}' is not allowed. "
                f"Allowed: {settings.ALLOWED_FILE_TYPES}",
            )

        file_data = await file.read()
        if len(file_data) > settings.max_file_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds maximum size of {settings.MAX_FILE_SIZE_MB}MB",
            )

        file_uuid = uuid.uuid4()
        storage_path = f"{org_id}/{candidate_id}/{file_uuid}_{file.filename}"

        await storage_service.upload_file(
            file_data=file_data,
            bucket=settings.MINIO_BUCKET,
            path=storage_path,
            content_type=file.content_type or "application/octet-stream",
        )

        resume = Resume(
            candidate_id=candidate_id,
            organization_id=org_id,
            file_name=file.filename or "resume",
            file_path=storage_path,
            file_size=len(file_data),
            file_type=file.content_type or "application/octet-stream",
            status=ResumeStatus.pending,
            embedding_status=EmbeddingStatus.pending,
        )
        self.db.add(resume)
        await self.db.flush()
        await self.db.refresh(resume)

        # Enqueue RQ background job
        self._enqueue_processing(str(resume.id), str(org_id))

        logger.info(
            "resume.uploaded",
            resume_id=str(resume.id),
            candidate_id=str(candidate_id),
            org_id=str(org_id),
            file_size=len(file_data),
        )

        return ResumeUploadResponse(
            resume_id=resume.id,
            candidate_id=candidate_id,
            file_name=resume.file_name,
            file_size=resume.file_size,
            status=resume.status,
        )

    def _enqueue_processing(self, resume_id: str, org_id: str) -> None:
        try:
            import redis
            from rq import Queue

            from app.core.config import settings

            r = redis.from_url(settings.REDIS_URL)
            q = Queue("resumes", connection=r)
            q.enqueue(
                "app.workers.resume_worker.process_resume_job",
                resume_id=resume_id,
                org_id=org_id,
                job_timeout=300,
                retry=__import__("rq.job", fromlist=["Retry"]).Retry(max=3, interval=60),
            )
            logger.info("resume.enqueued", resume_id=resume_id)
        except Exception as exc:
            logger.warning(
                "resume.enqueue_failed",
                resume_id=resume_id,
                error=str(exc),
            )

    async def get_resume(self, resume_id: UUID, org_id: UUID) -> ResumeResponse:
        resume = await self._get_in_org(resume_id, org_id)
        return ResumeResponse.model_validate(resume)

    async def get_processing_status(
        self, resume_id: UUID, org_id: UUID
    ) -> ResumeProcessingStatus:
        resume = await self._get_in_org(resume_id, org_id)
        return ResumeProcessingStatus(
            resume_id=resume.id,
            status=resume.status,
            embedding_status=resume.embedding_status,
            chunk_count=resume.chunk_count,
            processing_error=resume.processing_error,
            processed_at=resume.processed_at,
        )

    async def delete_resume(self, resume_id: UUID, org_id: UUID, current_user: User) -> bool:
        resume = await self._get_in_org(resume_id, org_id)

        deleted_from_storage = await storage_service.delete_file(
            bucket=settings.MINIO_BUCKET,
            path=resume.file_path,
        )

        result = await self.repo.delete(resume_id, soft=True)
        logger.info(
            "resume.deleted",
            resume_id=str(resume_id),
            storage_deleted=deleted_from_storage,
        )
        return result

    async def retry_processing(
        self, resume_id: UUID, org_id: UUID, current_user: User
    ) -> None:
        resume = await self._get_in_org(resume_id, org_id)
        if resume.status not in (ResumeStatus.failed, ResumeStatus.pending):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only failed or pending resumes can be retried",
            )
        await self.repo.update_processing_status(resume_id, ResumeStatus.pending)
        self._enqueue_processing(str(resume_id), str(org_id))
        logger.info("resume.retry_enqueued", resume_id=str(resume_id))

    async def get_download_url(
        self, resume_id: UUID, org_id: UUID
    ) -> PresignedUrlResponse:
        resume = await self._get_in_org(resume_id, org_id)
        url = await storage_service.get_presigned_url(
            bucket=settings.MINIO_BUCKET,
            path=resume.file_path,
            expires=3600,
        )
        return PresignedUrlResponse(url=url, expires_in=3600)

    async def _get_in_org(self, resume_id: UUID, org_id: UUID) -> Resume:
        resume = await self.repo.get_by_org_and_id(org_id, resume_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found",
            )
        return resume
