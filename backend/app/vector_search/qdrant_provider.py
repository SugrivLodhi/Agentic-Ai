import os
import json
from typing import List, Tuple, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.core.config import settings
from app.models.product import Product
from app.openai.client import OpenAIClient
from app.vector_search.provider import VectorSearchProvider

class QdrantVectorSearchProvider(VectorSearchProvider):
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        self.collection_name = "products"
        self._cache_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "embeddings_cache.json"
        )

    def initialize(self, products: List[Product], openai_client: OpenAIClient) -> None:
        """Create Qdrant collection and upload product embedding points if empty."""
        # 1. Create collection if it does not exist
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        
        if not exists:
            print(f"Creating Qdrant collection '{self.collection_name}'...")
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
            )

        # 2. Check point count in collection
        points_count = self.client.count(collection_name=self.collection_name).count
        if points_count > 0:
            print(f"Qdrant collection '{self.collection_name}' already contains points.")
            return

        print(f"Seeding Qdrant collection '{self.collection_name}'...")

        # 3. Load embeddings cache or generate them
        embeddings = {}
        cache_loaded = False
        if os.path.exists(self._cache_file):
            try:
                with open(self._cache_file, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                    if all(str(p.id) in cached for p in products):
                        embeddings = {int(k): v for k, v in cached.items()}
                        cache_loaded = True
                        print("Loaded product embeddings from disk cache for Qdrant upload.")
            except Exception as e:
                print(f"Failed loading cache for Qdrant: {e}")

        if not cache_loaded:
            print("No valid embeddings cache. Generating embeddings from OpenAI for Qdrant...")
            new_cache = {}
            for p in products:
                text_to_embed = (
                    f"Name: {p.name}. Category: {p.category}. Brand: {p.brand}. "
                    f"Description: {p.description} Target genres: {', '.join(p.genres)}. "
                    f"Recommended for skill level: {p.skill_level}. Price: {p.price} INR. Rating: {p.rating}."
                )
                try:
                    vector = openai_client.get_embedding(text_to_embed)
                    embeddings[p.id] = vector
                    new_cache[p.id] = vector
                except Exception as e:
                    print(f"Error generating embedding for {p.id}: {e}")
                    embeddings[p.id] = [0.0] * 1536

            # Write cache so we don't have to hit OpenAI again
            try:
                os.makedirs(os.path.dirname(self._cache_file), exist_ok=True)
                with open(self._cache_file, "w", encoding="utf-8") as f:
                    json.dump(new_cache, f)
            except Exception as e:
                print(f"Failed caching embeddings: {e}")

        # 4. Upsert points to Qdrant
        points = []
        for p in products:
            vector = embeddings.get(p.id, [0.0] * 1536)
            points.append(
                PointStruct(
                    id=p.id,
                    vector=vector,
                    payload=p.model_dump()
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        print(f"Qdrant collection successfully seeded with {len(points)} points.")

    def search(self, query_vector: List[float], limit: int = 5) -> List[Tuple[int, float]]:
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [(hit.id, hit.score) for hit in results]

    def similar_products(self, product_id: int, limit: int = 5) -> List[Tuple[int, float]]:
        # Retrieve target product vector
        points = self.client.retrieve(
            collection_name=self.collection_name,
            ids=[product_id],
            with_vectors=True
        )
        if not points:
            return []
        
        target_vector = points[0].vector
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=target_vector,
            limit=limit + 1
        )
        
        # Filter out self
        return [(hit.id, hit.score) for hit in results if hit.id != product_id][:limit]
