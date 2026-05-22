"""Re-index Qdrant using hash embeddings (offline-safe)."""

import asyncio
import os

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ["OPENAI_API_KEY"] = ""
os.environ["USE_LOCAL_EMBEDDINGS"] = "false"

from app.database import AsyncSessionLocal, engine
from app.repositories.product_repository import ProductRepository
from app.services.ai.qdrant_service import QdrantService


async def main() -> None:
    async with AsyncSessionLocal() as session:
        products = await ProductRepository().get_all_for_embedding(session)
        await QdrantService().index_all_products(session, products)
        await session.commit()
        print(f"Indexed {len(products)} products in Qdrant")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        asyncio.run(engine.dispose())
