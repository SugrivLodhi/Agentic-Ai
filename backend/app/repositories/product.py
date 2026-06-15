import json
import os
from typing import List, Optional
from app.models.product import Product

class ProductRepository:
    def __init__(self):
        self._products: List[Product] = []
        self._load_products()

    def _load_products(self):
        data_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "products.json"
        )
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Product data file not found at {data_path}")
        
        with open(data_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            self._products = [Product(**item) for item in raw_data]

    def get_all(self) -> List[Product]:
        return self._products

    def get_by_id(self, product_id: int) -> Optional[Product]:
        for product in self._products:
            if product.id == product_id:
                return product
        return None

    def get_by_category(self, category: str) -> List[Product]:
        return [p for p in self._products if p.category.lower() == category.lower()]
