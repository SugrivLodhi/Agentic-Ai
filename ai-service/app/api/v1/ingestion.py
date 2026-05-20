from __future__ import annotations

import json
from typing import Annotated, Any

import redis.asyncio as aioredis
import structlog
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.api.deps import get_ingestion_pipeline
from app.core.config import settings
from app.pipelines.ingestion_pipeline import ResumeIngestionPipeline
from app.workers.worker_config import get_queue

logger = structlog.get_logger(__name__)
router = APIRouter()


# ── Request / Response models ────────────────────────────────

class IngestResumeRequest(BaseModel):
    resume_id: str = Field(..., description="Unique resume identifier")
    candidate_id: str = Field(..., description="Candidate identifier")
    job_id: str = Field(..., description="Job posting identifier")
    org_id: str = Field(..., description="Organization identifier")
    file_path: str = Field(..., description="MinIO object path (e.g., org_id/resumes/file.pdf)")
    file_type: str = Field(default="pdf", description="File extension: pdf, docx, txt")
    priority: str = Field(default="default", description="Queue priority: high, default, low")


class IngestResponse(BaseModel):
    rq_job_id: str
    resume_id: str
    status: str
    message: str


class ProcessingStatusResponse(BaseModel):
    resume_id: str
    status: str
    message: str
    progress: int
    rq_job_id: str | None = None


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "",
    response_model=IngestResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger resume ingestion",
)
async def ingest_resume(
    body: IngestResumeRequest,
) -> IngestResponse:
    """
    Enqueue a resume for async processing via RQ.
    Processing includes: download → parse → embed → store in Qdrant → update DB.
    """
    from app.workers.resume_processor import process_resume

    try:
        queue = get_queue(body.priority if body.priority in ("high", "default", "low") else "default")
        rq_job = queue.enqueue(
            process_resume,
            job_payload=body.model_dump(),
            job_id=f"resume_{body.resume_id}",
            retry=3,
            job_timeout=600,
            result_ttl=3600,
            failure_ttl=86400,
        )
        logger.info(
            "resume_ingestion_enqueued",
            resume_id=body.resume_id,
            rq_job_id=rq_job.id,
            queue=queue.name,
        )
        return IngestResponse(
            rq_job_id=rq_job.id,
            resume_id=body.resume_id,
            status="queued",
            message=f"Resume queued for processing on '{queue.name}' queue",
        )
    except Exception as exc:
        logger.error("ingestion_enqueue_failed", resume_id=body.resume_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to enqueue resume: {exc}",
        )


@router.post(
    "/sync",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Synchronous resume ingestion (for testing/webhooks)",
)
async def ingest_resume_sync(
    body: IngestResumeRequest,
    pipeline: Annotated[ResumeIngestionPipeline, Depends(get_ingestion_pipeline)],
) -> dict[str, Any]:
    """
    Run the ingestion pipeline synchronously (blocking). Use for small files or tests.
    """
    result = await pipeline.process(body.model_dump())
    return {
        "success": result.success,
        "resume_id": result.resume_id,
        "candidate_id": result.candidate_id,
        "steps_completed": result.steps_completed,
        "point_ids_count": len(result.point_ids),
        "error": result.error,
    }


@router.get(
    "/{resume_id}/status",
    response_model=ProcessingStatusResponse,
    summary="Get resume processing status",
)
async def get_processing_status(resume_id: str, request: Request) -> ProcessingStatusResponse:
    """
    Check the processing status of a resume from Redis.
    """
    redis_client: aioredis.Redis = request.app.state.redis_client
    key = f"resume_processing:{resume_id}"
    raw = await redis_client.get(key)

    if not raw:
        return ProcessingStatusResponse(
            resume_id=resume_id,
            status="unknown",
            message="No processing record found. Job may not have started yet.",
            progress=0,
        )

    data = json.loads(raw)
    return ProcessingStatusResponse(
        resume_id=resume_id,
        status=data.get("status", "unknown"),
        message=data.get("message", ""),
        progress=data.get("progress", 0),
    )
