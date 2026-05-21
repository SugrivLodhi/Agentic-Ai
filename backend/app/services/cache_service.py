"""Redis cache service."""

import json
from typing import Any

import redis.asyncio as redis

from app.config import get_settings


class CacheService:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: redis.Redis | None = None

    async def connect(self) -> None:
        if self._client is None:
            self._client = redis.from_url(self._settings.redis_url, decode_responses=True)

    async def disconnect(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None

    async def get(self, key: str) -> Any | None:
        await self.connect()
        value = await self._client.get(key)  # type: ignore[union-attr]
        return json.loads(value) if value else None

    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        await self.connect()
        await self._client.set(key, json.dumps(value), ex=ttl)  # type: ignore[union-attr]

    async def delete(self, key: str) -> None:
        await self.connect()
        await self._client.delete(key)  # type: ignore[union-attr]
