"""Update product images, 3D model, and audio URLs in the existing database."""

import asyncio
import os

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

from sqlalchemy import select

from app.database import AsyncSessionLocal, engine
from app.models.product import Product
from seed import DEFAULT_AUDIO, GLTF_CDN, PRODUCTS

MODEL_URLS = {p["name"]: p["model_3d_url"] for p in PRODUCTS}
IMAGE_URLS = {p["name"]: p["images"] for p in PRODUCTS}


async def main() -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Product))
        products = result.scalars().all()
        for product in products:
            product.audio_url = DEFAULT_AUDIO
            if product.name in MODEL_URLS:
                product.model_3d_url = MODEL_URLS[product.name]
            elif "githubusercontent.com" in product.model_3d_url:
                product.model_3d_url = product.model_3d_url.replace(
                    "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Models/master/2.0",
                    GLTF_CDN,
                ).replace("/Guitar/glTF-Binary/Guitar.glb", "/FlightHelmet/glTF-Binary/FlightHelmet.glb")
            if product.name in IMAGE_URLS:
                product.images = IMAGE_URLS[product.name]
            elif product.images and any("unsplash.com" in url for url in product.images):
                # Fallback: map by product id order if name changed
                fallback = list(IMAGE_URLS.values())
                if 0 < product.id <= len(fallback):
                    product.images = fallback[product.id - 1]
        await session.commit()
        print(f"Updated {len(products)} products with local images and asset URLs.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        asyncio.run(engine.dispose())
