from pydantic import BaseModel, Field
from typing import List

class Product(BaseModel):
    id: int = Field(..., description="Unique ID of the product")
    name: str = Field(..., description="Name of the musical instrument or accessory")
    category: str = Field(..., description="Category of the instrument (e.g. Acoustic Guitar, Keyboard)")
    brand: str = Field(..., description="Manufacturer brand name")
    price: float = Field(..., description="Price in INR")
    genres: List[str] = Field(default=[], description="List of musical genres this instrument is commonly used for")
    skill_level: str = Field(..., description="Skill level (Beginner, Intermediate, Advanced, All)")
    description: str = Field(..., description="Detailed text description of the product")
    rating: float = Field(..., description="User rating out of 5.0")
