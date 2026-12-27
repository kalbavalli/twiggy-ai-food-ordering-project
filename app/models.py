from typing import Optional
from sqlmodel import SQLModel, Field
class Food(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: str
    price: int
    vegetarian: bool
    spice: int
    delivery: int
    ingredients: str
    allergens: str
    allergen_data_complete: bool = True
    emoji: str = "🍽️"
    available: bool = True
class Cart(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True)
    food_id: int
    quantity: int = 1
class Order(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str
    items_json: str
    total: int
    status: str = "confirmed"
