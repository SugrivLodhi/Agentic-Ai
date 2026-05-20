from __future__ import annotations

import asyncio
import io
from functools import partial

import structlog
from minio import Minio
from minio.error import S3Error

from app.core.config import settings

logger = structlog.get_logger(__name__)


class StorageService:
    """Async-compatible MinIO wrapper for downloading resume files."""

    def __init__(self) -> None:
        self._client = Minio(
            endpoint=settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self._default_bucket = settings.MINIO_BUCKET

    async def download_file(self, path: str, bucket: str | None = None) -> bytes:
        """
        Download a file from MinIO asynchronously.
        Runs the synchronous MinIO SDK call in a thread pool.
        """
        bucket = bucket or self._default_bucket
        loop = asyncio.get_running_loop()
        try:
            data = await loop.run_in_executor(
                None,
                partial(self._sync_download, bucket, path),
            )
            logger.info("file_downloaded", bucket=bucket, path=path, size_bytes=len(data))
            return data
        except S3Error as exc:
            logger.error("minio_download_error", bucket=bucket, path=path, error=str(exc))
            raise

    def _sync_download(self, bucket: str, path: str) -> bytes:
        response = self._client.get_object(bucket, path)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    async def file_exists(self, path: str, bucket: str | None = None) -> bool:
        """Check whether a file exists in MinIO."""
        bucket = bucket or self._default_bucket
        loop = asyncio.get_running_loop()
        try:
            await loop.run_in_executor(
                None,
                partial(self._client.stat_object, bucket, path),
            )
            return True
        except S3Error:
            return False
