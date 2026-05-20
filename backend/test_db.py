"""Quick DB connectivity test."""
import asyncio
import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(__file__))

async def main():
    from app.core.config import settings
    print(f"DB URL: {settings.DATABASE_URL[:50]}...")
    
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy import text

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT count(*) FROM users"))
            count = result.scalar()
            print(f"Users table count: {count}")
        print("DB connection: OK")
    except Exception as e:
        print(f"DB connection ERROR: {e}")
    finally:
        await engine.dispose()

asyncio.run(main())
