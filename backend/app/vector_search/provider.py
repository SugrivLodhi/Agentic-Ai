import os
import json
import math
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any
from app.models.product import Product
from app.openai.client import OpenAIClient

class VectorSearchProvider(ABC):
    @abstractmethod
    def initialize(self, products: List[Product], openai_client: OpenAIClient) -> None:
        """Generate/load embeddings for all products and store them in memory."""
        pass

    @abstractmethod
    def search(self, query_vector: List[float], limit: int = 5) -> List[Tuple[int, float]]:
        """Search products using cosine similarity, returning a list of (product_id, score)."""
        pass

    @abstractmethod
    def similar_products(self, product_id: int, limit: int = 5) -> List[Tuple[int, float]]:
        """Find similar products based on embedding cosine similarity."""
        pass


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Compute cosine similarity between two float vectors."""
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = math.sqrt(sum(a * a for a in v1))
    magnitude_v2 = math.sqrt(sum(b * b for b in v2))
    
    if magnitude_v1 == 0.0 or magnitude_v2 == 0.0:
        return 0.0
    
    return dot_product / (magnitude_v1 * magnitude_v2)


class InMemoryVectorSearchProvider(VectorSearchProvider):
    def __init__(self):
        self._embeddings: Dict[int, List[float]] = {}
        self._products: Dict[int, Product] = {}
        self._cache_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "embeddings_cache.json"
        )

    def initialize(self, products: List[Product], openai_client: OpenAIClient) -> None:
        self._products = {p.id: p for p in products}
        
        # Load from cache if possible to save API cost and speed up startup
        cache_loaded = False
        if os.path.exists(self._cache_file):
            try:
                with open(self._cache_file, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                    # Cache is valid if it contains all current product IDs
                    if all(str(p.id) in cached for p in products):
                        self._embeddings = {int(k): v for k, v in cached.items()}
                        cache_loaded = True
                        print("Loaded product embeddings from local disk cache.")
            except Exception as e:
                print(f"Failed to load embeddings cache: {e}. Re-generating...")

        if not cache_loaded:
            print("Generating new product embeddings via OpenAI...")
            new_cache = {}
            for p in products:
                # Construct descriptive string for embedding
                text_to_embed = (
                    f"Name: {p.name}. Category: {p.category}. Brand: {p.brand}. "
                    f"Description: {p.description} Target genres: {', '.join(p.genres)}. "
                    f"Recommended for skill level: {p.skill_level}. Price: {p.price} INR. Rating: {p.rating}."
                )
                try:
                    vector = openai_client.get_embedding(text_to_embed)
                    self._embeddings[p.id] = vector
                    new_cache[p.id] = vector
                except Exception as e:
                    print(f"Error generating embedding for product {p.id}: {e}")
                    # Placeholder zero vector if API fails to prevent startup crash
                    self._embeddings[p.id] = [0.0] * 1536
            
            # Save cache
            try:
                os.makedirs(os.path.dirname(self._cache_file), exist_ok=True)
                with open(self._cache_file, "w", encoding="utf-8") as f:
                    json.dump(new_cache, f)
                print("Successfully cached embeddings to disk.")
            except Exception as e:
                print(f"Failed to write embeddings cache: {e}")

    def search(self, query_vector: List[float], limit: int = 5) -> List[Tuple[int, float]]:
        scores = []
        for pid, vector in self._embeddings.items():
            sim = cosine_similarity(query_vector, vector)
            scores.append((pid, sim))
        
        # Sort by similarity score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:limit]

    def similar_products(self, product_id: int, limit: int = 5) -> List[Tuple[int, float]]:
        if product_id not in self._embeddings:
            return []
        
        target_vector = self._embeddings[product_id]
        scores = []
        for pid, vector in self._embeddings.items():
            if pid == product_id:
                continue
            sim = cosine_similarity(target_vector, vector)
            scores.append((pid, sim))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:limit]
