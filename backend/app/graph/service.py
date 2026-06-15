from abc import ABC, abstractmethod
from typing import List
from app.models.product import Product
from app.repositories.product import ProductRepository

class GraphService(ABC):
    @abstractmethod
    def get_related_products(self, product_id: int) -> List[Product]:
        """Get similar products based on graph-like category and price matches."""
        pass

    @abstractmethod
    def get_accessories(self, product_id: int) -> List[Product]:
        """Get related accessories for a given instrument."""
        pass

    @abstractmethod
    def get_genre_products(self, genre: str) -> List[Product]:
        """Get instruments commonly played in a given music genre."""
        pass

    @abstractmethod
    def get_brand_products(self, brand: str) -> List[Product]:
        """Get all products associated with a specific brand."""
        pass


class InMemoryGraphService(GraphService):
    def __init__(self, product_repository: ProductRepository):
        self.repo = product_repository

    def get_related_products(self, product_id: int) -> List[Product]:
        target = self.repo.get_by_id(product_id)
        if not target:
            return []

        # Find products in the same category but different IDs, sorted by closest price
        all_products = self.repo.get_all()
        related = [
            p for p in all_products 
            if p.category == target.category and p.id != target.id
        ]
        
        # Sort by price difference
        related.sort(key=lambda x: abs(x.price - target.price))
        return related[:4]

    def get_accessories(self, product_id: int) -> List[Product]:
        target = self.repo.get_by_id(product_id)
        if not target:
            return []

        category_lower = target.category.lower()
        all_products = self.repo.get_all()
        accessories = []

        # Define instrument category to accessory categories mappings
        # (This acts as the graph edges between Instrument nodes and Accessory nodes)
        if "guitar" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Guitar Accessory", "Guitar Pedal", "Amplifier"]
            ]
        elif "keyboard" in category_lower or "piano" in category_lower or "synthesizer" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Keyboard Accessory", "Headphones"]
            ]
        elif "drum" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Drum Accessory", "Headphones"]
            ]
        elif "violin" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Violin Accessory"]
            ]
        elif "saxophone" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Saxophone Accessory", "Microphone"]
            ]
        elif "flute" in category_lower:
            accessories = [
                p for p in all_products 
                if p.category in ["Microphone"]
            ]

        # Return accessories sorted by rating
        accessories.sort(key=lambda x: x.rating, reverse=True)
        return accessories[:4]

    def get_genre_products(self, genre: str) -> List[Product]:
        all_products = self.repo.get_all()
        # Find products containing the genre in their genres list
        matches = [
            p for p in all_products 
            if any(g.lower() == genre.lower() for g in p.genres)
        ]
        matches.sort(key=lambda x: x.rating, reverse=True)
        return matches

    def get_brand_products(self, brand: str) -> List[Product]:
        all_products = self.repo.get_all()
        matches = [p for p in all_products if p.brand.lower() == brand.lower()]
        matches.sort(key=lambda x: x.rating, reverse=True)
        return matches
