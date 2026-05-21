"""Wait for PostgreSQL before running migrations."""

import asyncio
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import get_settings


async def wait_for_db(max_retries: int = 30, delay: int = 2) -> bool:
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    for attempt in range(max_retries):
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            await engine.dispose()
            return True
        except Exception:
            print(f"PostgreSQL not ready (attempt {attempt + 1}/{max_retries})...")
            await asyncio.sleep(delay)
    await engine.dispose()
    return False


if __name__ == "__main__":
    ok = asyncio.run(wait_for_db())
    sys.exit(0 if ok else 1)
