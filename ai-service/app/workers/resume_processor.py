from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import Any

import httpx
import redis
import structlog

from app.core.config import settings
from app.core.logging import configure_logging

logger = structlog.get_logger(__name__)


def _get_redis_conn() -> redis.Redis:
    return redis.from_url(settings.REDIS_URL, decode_responses=True)


def _update_job_progress(
    redis_conn: redis.Redis,
    resume_id: str,
    status: str,
    message: str,
    progress: int = 0,
) -> None:
    key = f"resume_processing:{resume_id}"
    redis_conn.setex(
        key,
        3600,  # TTL: 1 hour
        json.dumps({"status": status, "message": message, "progress": progress, "updated_at": time.time()}),
    )


def _notify_backend_failure(resume_id: str, candidate_id: str, error: str) -> None:
    """Synchronously call the main backend to mark resume as failed."""
    try:
        with httpx.Client(base_url=settings.MAIN_BACKEND_URL, timeout=10) as client:
            client.patch(
                f"/api/v1/internal/resumes/{resume_id}/status",
                json={"status": "failed", "error": error, "candidate_id": candidate_id},
            )
    except Exception as exc:
        logging.warning(f"Failed to notify backend of failure: {exc}")


def _trigger_ai_scoring(resume_id: str, candidate_id: str, job_id: str, org_id: str) -> None:
    """Asynchronously trigger AI scoring after successful ingestion."""
    try:
        with httpx.Client(base_url=settings.MAIN_BACKEND_URL, timeout=10) as client:
            client.post(
                "/api/v1/internal/ai/trigger-scoring",
                json={"resume_id": resume_id, "candidate_id": candidate_id, "job_id": job_id, "org_id": org_id},
            )
    except Exception as exc:
        logging.warning(f"Failed to trigger AI scoring: {exc}")


def process_resume(job_payload: dict[str, Any]) -> dict[str, Any]:
    """
    RQ job function — synchronous wrapper around the async ingestion pipeline.
    Called by the RQ worker process.

    Retry behavior: max 3 attempts with exponential backoff (configured in enqueue).
    On failure: updates resume status in main backend + writes to dead-letter queue key.
    On success: triggers AI scoring for the candidate.
    """
    configure_logging(settings.LOG_LEVEL)
    resume_id = job_payload.get("resume_id", "unknown")
    candidate_id = job_payload.get("candidate_id", "unknown")
    job_id = job_payload.get("job_id", "")
    org_id = job_payload.get("org_id", "")

    log = logger.bind(resume_id=resume_id, candidate_id=candidate_id)
    log.info("rq_job_started", queue="resume_processing")

    redis_conn = _get_redis_conn()
    _update_job_progress(redis_conn, resume_id, "processing", "Job started", progress=5)

    try:
        from qdrant_client import AsyncQdrantClient

        from app.pipelines.ingestion_pipeline import ResumeIngestionPipeline
        from app.services.embedding_service import EmbeddingService
        from app.services.qdrant_service import QdrantService
        from app.services.resume_parser import ResumeParser
        from app.services.storage_service import StorageService

        async def _run_pipeline() -> dict[str, Any]:
            qdrant_async_client = AsyncQdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.qdrant_api_key_or_none,
                timeout=30,
            )
            http_client = httpx.AsyncClient(
                base_url=settings.MAIN_BACKEND_URL,
                timeout=httpx.Timeout(30.0),
            )

            pipeline = ResumeIngestionPipeline(
                storage_service=StorageService(),
                resume_parser=ResumeParser(),
                embedding_service=EmbeddingService(),
                qdrant_service=QdrantService(client=qdrant_async_client),
                http_client=http_client,
            )

            try:
                _update_job_progress(redis_conn, resume_id, "processing", "Downloading resume", progress=15)
                result = await pipeline.process(job_payload)
                return {
                    "success": result.success,
                    "resume_id": result.resume_id,
                    "point_ids": result.point_ids,
                    "steps_completed": result.steps_completed,
                    "error": result.error,
                }
            finally:
                await http_client.aclose()
                await qdrant_async_client.close()

        result = asyncio.run(_run_pipeline())

        if result["success"]:
            _update_job_progress(redis_conn, resume_id, "completed", "Processing complete", progress=100)
            log.info("rq_job_succeeded", steps=result.get("steps_completed"))
            _trigger_ai_scoring(resume_id, candidate_id, job_id, org_id)
            return result
        else:
            error_msg = result.get("error", "Unknown pipeline error")
            _update_job_progress(redis_conn, resume_id, "failed", error_msg, progress=0)
            _notify_backend_failure(resume_id, candidate_id, error_msg)
            raise RuntimeError(f"Pipeline failed: {error_msg}")

    except Exception as exc:
        error_str = str(exc)
        log.error("rq_job_failed", error=error_str, exc_info=True)
        _update_job_progress(redis_conn, resume_id, "failed", error_str, progress=0)
        _notify_backend_failure(resume_id, candidate_id, error_str)

        # Write to dead-letter Redis key for manual inspection
        redis_conn.lpush(
            "dead_letter:resume_processing",
            json.dumps({"payload": job_payload, "error": error_str, "timestamp": time.time()}),
        )
        redis_conn.ltrim("dead_letter:resume_processing", 0, 999)  # keep last 1000

        raise  # RQ needs the exception re-raised to mark job as failed
