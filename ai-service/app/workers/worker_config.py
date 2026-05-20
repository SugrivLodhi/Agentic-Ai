from __future__ import annotations

import logging
import os
import signal
import sys
from typing import Any

import redis
import structlog
from rq import Queue, Worker
from rq.job import Job

from app.core.config import settings
from app.core.logging import configure_logging

logger = structlog.get_logger(__name__)

# ── Queue definitions ────────────────────────────────────────
QUEUE_HIGH = "high"
QUEUE_DEFAULT = "default"
QUEUE_LOW = "low"

ALL_QUEUES = [QUEUE_HIGH, QUEUE_DEFAULT, QUEUE_LOW]


def get_redis_connection() -> redis.Redis:
    return redis.from_url(
        settings.REDIS_URL,
        decode_responses=False,  # RQ requires bytes
        socket_connect_timeout=10,
        socket_timeout=10,
        retry_on_timeout=True,
    )


def get_queue(name: str = QUEUE_DEFAULT) -> Queue:
    conn = get_redis_connection()
    return Queue(name=name, connection=conn, default_timeout=600)


def on_job_failure(job: Job, connection: redis.Redis, type: Any, value: Any, traceback: Any) -> None:
    """Called by RQ on job failure after all retries exhausted."""
    logger.error(
        "rq_job_exhausted",
        job_id=job.id,
        func=job.func_name,
        error_type=type.__name__ if type else "unknown",
        error=str(value),
    )


def on_job_success(job: Job, connection: redis.Redis, result: Any, *args: Any, **kwargs: Any) -> None:
    logger.info("rq_job_succeeded", job_id=job.id, func=job.func_name)


def setup_signal_handlers(worker: Worker) -> None:
    """Graceful shutdown on SIGTERM/SIGINT."""
    def handle_shutdown(signum: int, frame: Any) -> None:
        logger.info("worker_shutdown_signal", signal=signum)
        worker.request_force_stop(signum, frame)

    signal.signal(signal.SIGTERM, handle_shutdown)
    signal.signal(signal.SIGINT, handle_shutdown)


def start_worker(queue_names: list[str] | None = None) -> None:
    """Start RQ worker — called as an entry point."""
    configure_logging(settings.LOG_LEVEL)
    logger.info("rq_worker_starting", queues=queue_names or ALL_QUEUES)

    conn = get_redis_connection()
    queues = [Queue(name=q, connection=conn) for q in (queue_names or ALL_QUEUES)]

    worker = Worker(
        queues=queues,
        connection=conn,
        name=f"ai-worker-{os.getpid()}",
    )

    setup_signal_handlers(worker)

    logger.info("rq_worker_ready", pid=os.getpid(), queues=[q.name for q in queues])
    worker.work(
        with_scheduler=True,
        burst=False,
    )


if __name__ == "__main__":
    queue_names_env = os.environ.get("RQ_QUEUES", ",".join(ALL_QUEUES))
    queue_list = [q.strip() for q in queue_names_env.split(",") if q.strip()]
    start_worker(queue_list)
