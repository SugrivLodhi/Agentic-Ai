from __future__ import annotations

import asyncio
import logging
from uuid import UUID

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = logging.getLogger(__name__)

QUEUE_NAME = "resumes"
QUEUE_NAMES = [QUEUE_NAME, "default"]


def get_worker():
    """Build and return an RQ Worker bound to the resumes queue."""
    import redis
    from rq import Queue, Worker

    r = redis.from_url(settings.REDIS_URL)
    queues = [Queue(name, connection=r) for name in QUEUE_NAMES]
    return Worker(queues, connection=r)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=10, max=60),
    reraise=True,
)
def _call_ai_service(resume_id: str, org_id: str) -> dict:
    """Call the external AI service synchronously (RQ jobs are sync)."""
    with httpx.Client(timeout=120) as client:
        response = client.post(
            f"{settings.AI_SERVICE_URL}/process-resume",
            json={"resume_id": resume_id, "org_id": org_id},
        )
        response.raise_for_status()
        return response.json()


def _update_status_sync(resume_id: str, status, error: str | None = None) -> None:
    """Update resume status synchronously via a new event loop."""

    async def _async_update():
        from app.db.session import get_db_context
        from app.models.resume import ResumeStatus
        from app.repositories.resume_repository import ResumeRepository

        async with get_db_context() as db:
            repo = ResumeRepository(db)
            await repo.update_processing_status(UUID(resume_id), status, error)

    asyncio.run(_async_update())


def _update_parsed_data_sync(
    resume_id: str,
    raw_text: str,
    parsed_data: dict,
    chunk_count: int,
) -> None:
    async def _async_update():
        from app.db.session import get_db_context
        from app.models.resume import EmbeddingStatus
        from app.repositories.resume_repository import ResumeRepository

        async with get_db_context() as db:
            repo = ResumeRepository(db)
            await repo.update_parsed_data(UUID(resume_id), raw_text, parsed_data)
            await repo.update_embedding_status(
                UUID(resume_id), EmbeddingStatus.completed, chunk_count
            )

    asyncio.run(_async_update())


def _update_candidate_score_sync(
    candidate_id: str,
    score: float,
    explanation: str,
) -> None:
    async def _async_update():
        from app.db.session import get_db_context
        from app.repositories.candidate_repository import CandidateRepository

        async with get_db_context() as db:
            repo = CandidateRepository(db)
            await repo.update_ai_score(UUID(candidate_id), score, explanation)

    asyncio.run(_async_update())


def process_resume_job(resume_id: str, org_id: str) -> None:
    """
    RQ job entry point: orchestrate resume processing via the AI service.

    Steps:
      1. Mark resume as 'processing'
      2. Call AI service (with retries)
      3. Persist parsed data and candidate score
      4. Mark resume as 'processed'
      5. On failure, mark resume as 'failed' with error message
    """
    from app.models.resume import ResumeStatus

    logger.info("resume_worker.started", extra={"resume_id": resume_id, "org_id": org_id})

    _update_status_sync(resume_id, ResumeStatus.processing)

    try:
        result = _call_ai_service(resume_id, org_id)

        raw_text: str = result.get("raw_text", "")
        parsed_data: dict = result.get("parsed_data", {})
        chunk_count: int = result.get("chunk_count", 0)
        candidate_id: str | None = result.get("candidate_id")
        ai_score: float | None = result.get("ai_score")
        ai_explanation: str = result.get("ai_explanation", "")

        _update_parsed_data_sync(resume_id, raw_text, parsed_data, chunk_count)

        if candidate_id and ai_score is not None:
            _update_candidate_score_sync(candidate_id, ai_score, ai_explanation)

        logger.info(
            "resume_worker.completed",
            extra={
                "resume_id": resume_id,
                "chunk_count": chunk_count,
                "ai_score": ai_score,
            },
        )

    except Exception as exc:
        error_msg = str(exc)
        logger.error(
            "resume_worker.failed",
            extra={"resume_id": resume_id, "error": error_msg},
        )
        _update_status_sync(resume_id, ResumeStatus.failed, error_msg)
        raise


if __name__ == "__main__":
    worker = get_worker()
    worker.work(with_scheduler=True)
