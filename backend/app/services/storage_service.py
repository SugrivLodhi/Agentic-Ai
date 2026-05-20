from __future__ import annotations

import asyncio
from functools import partial
from io import BytesIO
from typing import Any

from minio import Minio
from minio.error import S3Error

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def _build_minio_client() -> Minio:
    return Minio(
        endpoint=settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )


class StorageService:
    def __init__(self) -> None:
        self._client: Minio | None = None

    @property
    def client(self) -> Minio:
        if self._client is None:
            self._client = _build_minio_client()
        return self._client

    def _ensure_bucket(self, bucket: str) -> None:
        if not self.client.bucket_exists(bucket):
            self.client.make_bucket(bucket)
            logger.info("storage.bucket_created", bucket=bucket)

    async def _run_sync(self, func, *args, **kwargs) -> Any:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, partial(func, *args, **kwargs))

    async def upload_file(
        self,
        file_data: bytes,
        bucket: str,
        path: str,
        content_type: str = "application/octet-stream",
    ) -> str:
        def _upload():
            self._ensure_bucket(bucket)
            data = BytesIO(file_data)
            self.client.put_object(
                bucket_name=bucket,
                object_name=path,
                data=data,
                length=len(file_data),
                content_type=content_type,
            )
            return f"{settings.MINIO_ENDPOINT}/{bucket}/{path}"

        url = await self._run_sync(_upload)
        logger.info("storage.uploaded", bucket=bucket, path=path, size=len(file_data))
        return url

    async def download_file(self, bucket: str, path: str) -> bytes:
        def _download():
            response = self.client.get_object(bucket_name=bucket, object_name=path)
            try:
                return response.read()
            finally:
                response.close()
                response.release_conn()

        data = await self._run_sync(_download)
        logger.info("storage.downloaded", bucket=bucket, path=path)
        return data

    async def delete_file(self, bucket: str, path: str) -> bool:
        def _delete():
            try:
                self.client.remove_object(bucket_name=bucket, object_name=path)
                return True
            except S3Error as exc:
                if exc.code == "NoSuchKey":
                    return False
                raise

        result = await self._run_sync(_delete)
        logger.info("storage.deleted", bucket=bucket, path=path, success=result)
        return result

    async def get_presigned_url(
        self,
        bucket: str,
        path: str,
        expires: int = 3600,
    ) -> str:
        from datetime import timedelta

        def _presign():
            return self.client.presigned_get_object(
                bucket_name=bucket,
                object_name=path,
                expires=timedelta(seconds=expires),
            )

        url = await self._run_sync(_presign)
        return url

    async def file_exists(self, bucket: str, path: str) -> bool:
        def _exists():
            try:
                self.client.stat_object(bucket_name=bucket, object_name=path)
                return True
            except S3Error as exc:
                if exc.code in ("NoSuchKey", "NoSuchBucket"):
                    return False
                raise

        return await self._run_sync(_exists)


storage_service = StorageService()
