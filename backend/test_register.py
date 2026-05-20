"""Test registration directly."""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

async def main():
    from app.db.session import AsyncSessionLocal
    from app.services.auth_service import AuthService
    from app.schemas.auth import RegisterRequest

    data = RegisterRequest(
        email="directtest@example.com",
        password="Test@1234",
        full_name="Direct Test",
        org_name="DirectTestOrg",
    )

    async with AsyncSessionLocal() as session:
        try:
            service = AuthService(session)
            result = await service.register(data)
            await session.commit()
            print("Registration SUCCESS")
            print(f"Access token: {result.access_token[:30]}...")
            print(f"User: {result.user}")
        except Exception as e:
            await session.rollback()
            import traceback
            print(f"Registration FAILED: {e}")
            traceback.print_exc()

asyncio.run(main())
