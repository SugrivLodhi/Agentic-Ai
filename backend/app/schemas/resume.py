from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.resume import EmbeddingStatus, ResumeStatus


class ResumeUploadResponse(BaseModel):
    resume_id: UUID
    candidate_id: UUID
    file_name: str
    file_size: int
    status: ResumeStatus
    message: str = "Resume uploaded and queued for processing"


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    organization_id: UUID
    file_name: str
    file_path: str
    file_size: int
    file_type: str
    status: ResumeStatus
    parsed_data: dict | None
    processing_error: str | None
    processed_at: datetime | None
    embedding_status: EmbeddingStatus
    chunk_count: int
    created_at: datetime
    updated_at: datetime


class ResumeProcessingStatus(BaseModel):
    resume_id: UUID
    status: ResumeStatus
    embedding_status: EmbeddingStatus
    chunk_count: int
    processing_error: str | None
    processed_at: datetime | None


class PresignedUrlResponse(BaseModel):
    url: str
    expires_in: int
