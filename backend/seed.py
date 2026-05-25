"""
Seed script — populates PostgreSQL with 10 dummy products and indexes embeddings in Qdrant.

Usage:
    python seed.py
"""

import asyncio
import os
import sys

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())

from sqlalchemy import select

from app.database import AsyncSessionLocal, engine
from app.models.category import Category
from app.models.product import Product
from app.models.review import ProductReview
from app.repositories.product_repository import ProductRepository
from app.services.ai.qdrant_service import QdrantService

# Local product images (bundled in frontend/public/products — reliable offline)
IMG = "/products"
DEFAULT_AUDIO = os.getenv("AUDIO_SAMPLE_URL", "http://localhost:8000/static/audio/sample.mp3")

# Khronos glTF samples via jsDelivr (CORS-friendly, stable URLs)
GLTF_CDN = "https://cdn.jsdelivr.net/gh/KhronosGroup/glTF-Sample-Models@master/2.0"

CATEGORIES = [
    {"name": "Guitars", "slug": "guitars", "description": "Acoustic and electric guitars"},
    {"name": "Keyboards", "slug": "keyboards", "description": "Digital pianos and synthesizers"},
    {"name": "Drums", "slug": "drums", "description": "Acoustic and electronic drum kits"},
    {"name": "Strings", "slug": "strings", "description": "Violins and bowed instruments"},
    {"name": "Studio", "slug": "studio", "description": "Microphones and recording gear"},
    {"name": "Indian Classical", "slug": "indian-classical", "description": "Tabla, harmonium and more"},
]

PRODUCTS = [
    {
        "name": "Yamaha FG800 Acoustic Guitar",
        "category_slug": "guitars",
        "brand": "Yamaha",
        "price": 18999.0,
        "description": (
            "The Yamaha FG800 is a legendary beginner-friendly acoustic guitar featuring a solid spruce top "
            "and nato/okume back and sides. Its warm, balanced tone and comfortable neck make it ideal for "
            "fingerstyle, strumming, and Bollywood ballads. Scalloped bracing enhances low-end response."
        ),
        "specs": {
            "body": "Dreadnought",
            "top": "Solid Spruce",
            "back_sides": "Nato/Okume",
            "neck": "Nato",
            "fretboard": "Rosewood",
            "strings": "Steel",
            "weight_kg": 2.1,
        },
        "tags": ["acoustic", "beginner", "warm tone", "fingerstyle", "bollywood"],
        "rating": 4.7,
        "model_3d_url": f"{GLTF_CDN}/FlightHelmet/glTF-Binary/FlightHelmet.glb",
        "images": [f"{IMG}/01-yamaha-guitar.svg"],
    },
    {
        "name": "Fender Player Stratocaster Electric",
        "category_slug": "guitars",
        "brand": "Fender",
        "price": 74999.0,
        "description": (
            "Iconic Fender Stratocaster with alder body and maple neck. Three Player Series single-coil pickups "
            "deliver crisp cleans and searing leads. Perfect for rock, blues, pop, and fusion genres."
        ),
        "specs": {
            "body": "Alder",
            "neck": "Maple",
            "pickups": "3x Player Series Single-Coil",
            "bridge": "2-Point Tremolo",
            "scale_length": '25.5"',
            "fretboard": "Pau Ferro",
        },
        "tags": ["electric", "rock", "blues", "intermediate", "versatile"],
        "rating": 4.8,
        "model_3d_url": f"{GLTF_CDN}/Avocado/glTF-Binary/Avocado.glb",
        "images": [f"{IMG}/02-fender-strat.svg"],
    },
    {
        "name": "Yamaha P-45 Digital Piano",
        "category_slug": "keyboards",
        "brand": "Yamaha",
        "price": 32999.0,
        "description": (
            "Compact 88-key weighted digital piano with Graded Hammer Standard action. Features 10 premium "
            "voices including grand piano and electric piano. Ideal for beginners, home practice, and portable gigs."
        ),
        "specs": {
            "keys": "88 GHS Weighted",
            "polyphony": 64,
            "voices": 10,
            "speakers": "6W x 2",
            "weight_kg": 11.5,
            "connectivity": "USB to Host",
        },
        "tags": ["keyboard", "piano", "beginner", "portable", "classical"],
        "rating": 4.6,
        "model_3d_url": f"{GLTF_CDN}/Box/glTF-Binary/Box.glb",
        "images": [f"{IMG}/03-yamaha-piano.svg"],
    },
    {
        "name": "Pearl Export EXX725S Drum Kit",
        "category_slug": "drums",
        "brand": "Pearl",
        "price": 54999.0,
        "description": (
            "Complete 5-piece drum kit with poplar shells delivering punchy attack and warm sustain. "
            "Includes hardware and cymbals-ready setup. Great for rock, metal, and live band performances."
        ),
        "specs": {
            "configuration": "22/10/12/16 + 14 Snare",
            "shell_material": "Poplar",
            "heads": "Coated batter / clear resonant",
            "hardware": "Included",
            "finish": "Jet Black",
        },
        "tags": ["drums", "rock", "live", "intermediate", "band"],
        "rating": 4.5,
        "model_3d_url": f"{GLTF_CDN}/CesiumMilkTruck/glTF-Binary/CesiumMilkTruck.glb",
        "images": [f"{IMG}/04-pearl-drums.svg"],
    },
    {
        "name": "Stentor Student II Violin",
        "category_slug": "strings",
        "brand": "Stentor",
        "price": 12499.0,
        "description": (
            "Hand-crafted student violin with solid spruce top and maple back. Produces a sweet, singing tone "
            "ideal for classical, film music, and meditation soundscapes. Includes bow and hard case."
        ),
        "specs": {
            "size": "4/4 Full Size",
            "top": "Solid Spruce",
            "back": "Solid Maple",
            "strings": "Steel Core",
            "bow": "Brazilwood included",
            "case": "Hard case included",
        },
        "tags": ["violin", "classical", "beginner", "meditation", "orchestral"],
        "rating": 4.4,
        "model_3d_url": f"{GLTF_CDN}/Duck/glTF-Binary/Duck.glb",
        "images": [f"{IMG}/05-stentor-violin.svg"],
    },
    {
        "name": "Shure SM7B Studio Microphone",
        "category_slug": "studio",
        "brand": "Shure",
        "price": 32999.0,
        "description": (
            "Industry-standard dynamic microphone with flat, wide-range frequency response. The SM7B excels at "
            "vocals, podcasting, and instrument recording with exceptional rejection of ambient noise."
        ),
        "specs": {
            "type": "Dynamic",
            "polar_pattern": "Cardioid",
            "frequency_response": "50Hz - 20kHz",
            "output_impedance": "150 ohms",
            "connector": "XLR",
            "weight_g": 765,
        },
        "tags": ["microphone", "studio", "podcast", "vocals", "professional"],
        "rating": 4.9,
        "model_3d_url": f"{GLTF_CDN}/AntiqueCamera/glTF-Binary/AntiqueCamera.glb",
        "images": [f"{IMG}/06-shure-mic.svg"],
    },
    {
        "name": "Korg Minilogue XD Synthesizer",
        "category_slug": "keyboards",
        "brand": "Korg",
        "price": 62999.0,
        "description": (
            "4-voice polyphonic analog synthesizer with digital multi-engine, 37 slim keys, and 500 presets. "
            "Create lush pads, aggressive bass, and cinematic textures for electronic and Bollywood fusion."
        ),
        "specs": {
            "voices": "4-voice polyphonic",
            "oscillators": "2 VCO + Multi Engine",
            "filter": "24dB LP/HP",
            "effects": "Reverb, Delay, Chorus",
            "sequencer": "16-step",
            "keys": 37,
        },
        "tags": ["synthesizer", "electronic", "analog", "advanced", "production"],
        "rating": 4.7,
        "model_3d_url": f"{GLTF_CDN}/SciFiHelmet/glTF-Binary/SciFiHelmet.glb",
        "images": [f"{IMG}/07-korg-synth.svg"],
    },
    {
        "name": "Professional Tabla Set (Bayan + Dayan)",
        "category_slug": "indian-classical",
        "brand": "Akbar Miyan",
        "price": 8999.0,
        "description": (
            "Hand-tuned tabla pair with sheesham wood dayan and copper bayan. Rich overtones perfect for "
            "Hindustani classical, Bollywood film sessions, and devotional music. Includes carry bag and gaddi."
        ),
        "specs": {
            "dayan_material": "Sheesham Wood",
            "bayan_material": "Copper",
            "heads": "Goat skin (Shyahi treated)",
            "dayan_pitch": "C# / D",
            "weight_kg": 4.5,
            "accessories": "Hammer, Gaddi, Bag",
        },
        "tags": ["tabla", "indian classical", "bollywood", "percussion", "devotional"],
        "rating": 4.6,
        "model_3d_url": f"{GLTF_CDN}/WaterBottle/glTF-Binary/WaterBottle.glb",
        "images": [f"{IMG}/08-tabla-set.svg"],
    },
    {
        "name": "Paloma Deluxe 9-Stop Harmonium",
        "category_slug": "indian-classical",
        "brand": "Paloma",
        "price": 14999.0,
        "description": (
            "Premium 39-key harmonium with 9 stops, 2 reed banks, and scale changer. Produces sustained "
            "drone-rich tones ideal for ghazals, bhajans, qawwali, and meditation music."
        ),
        "specs": {
            "keys": 39,
            "stops": 9,
            "reeds": "Brass - 2 banks",
            "bellows": "7-fold",
            "scale_changer": "Yes",
            "finish": "Teak Wood",
        },
        "tags": ["harmonium", "indian classical", "meditation", "ghazal", "bhajan"],
        "rating": 4.5,
        "model_3d_url": f"{GLTF_CDN}/Lantern/glTF-Binary/Lantern.glb",
        "images": [f"{IMG}/09-harmonium.svg"],
    },
    {
        "name": "Ibanez SR400E Bass Guitar",
        "category_slug": "guitars",
        "brand": "Ibanez",
        "price": 42999.0,
        "description": (
            "Slim, fast-playing 5-piece maple/walnut neck bass with mahogany body. Dual humbucking pickups "
            "deliver deep, punchy low end for funk, jazz, rock, and fusion ensembles."
        ),
        "specs": {
            "body": "Mahogany",
            "neck": "5-piece Maple/Walnut",
            "pickups": "2x PowerSpan Dual Coil",
            "frets": 24,
            "scale_length": '34"',
            "strings": 4,
        },
        "tags": ["bass", "funk", "jazz", "intermediate", "band"],
        "rating": 4.6,
        "model_3d_url": f"{GLTF_CDN}/DamagedHelmet/glTF-Binary/DamagedHelmet.glb",
        "images": [f"{IMG}/10-ibanez-bass.svg"],
    },
]

REVIEWS = [
    ("Arjun M.", 5.0, "Perfect starter guitar", "Warm tone and easy to play. Great for Bollywood covers."),
    ("Priya S.", 4.5, "Solid build quality", "Stays in tune well. The spruce top really opens up after a few weeks."),
    ("Rahul K.", 4.0, "Good value", "Slightly high action out of the box but a quick setup fixed it."),
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.execute(select(Product))
        if existing.scalars().first():
            print("Products already seeded. Indexing Qdrant only...")
            repo = ProductRepository()
            all_products = await repo.get_all_for_embedding(session)
            try:
                qdrant = QdrantService()
                await qdrant.index_all_products(session, all_products)
                await session.commit()
                print("Qdrant indexing complete.")
            except Exception as exc:
                print(f"Qdrant indexing skipped: {exc}")
            return

        category_map: dict[str, Category] = {}
        for cat_data in CATEGORIES:
            category = Category(**cat_data)
            session.add(category)
            category_map[cat_data["slug"]] = category

        await session.flush()

        products: list[Product] = []
        for pdata in PRODUCTS:
            product = Product(
                name=pdata["name"],
                category_id=category_map[pdata["category_slug"]].id,
                brand=pdata["brand"],
                price=pdata["price"],
                description=pdata["description"],
                specs=pdata["specs"],
                audio_url=DEFAULT_AUDIO,
                model_3d_url=pdata["model_3d_url"],
                images=pdata["images"],
                tags=pdata["tags"],
                rating=pdata["rating"],
                stock=15,
            )
            session.add(product)
            products.append(product)

        await session.flush()

        for i, product in enumerate(products):
            for j, (author, rating, title, content) in enumerate(REVIEWS):
                session.add(
                    ProductReview(
                        product_id=product.id,
                        author=author,
                        rating=rating - (i % 3) * 0.2,
                        title=title,
                        content=content,
                    )
                )

        await session.commit()
        print(f"Seeded {len(products)} products and {len(CATEGORIES)} categories.")

        # Reload with relationships for embedding
        repo = ProductRepository()
        all_products = await repo.get_all_for_embedding(session)

        print("Indexing embeddings in Qdrant (this may take a minute on first run)...")
        try:
            qdrant = QdrantService()
            await qdrant.index_all_products(session, all_products)
            await session.commit()
            print("Qdrant indexing complete.")
        except Exception as exc:
            print(f"Qdrant indexing skipped: {exc}")


async def main() -> None:
    try:
        await seed()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
