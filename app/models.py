from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    criteria: List["Criterion"] = Relationship(back_populates="category")
    products: List["Product"] = Relationship(back_populates="category")

class Criterion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    weight: float
    category_id: int = Field(foreign_key="category.id")
    category: Optional[Category] = Relationship(back_populates="criteria")

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    category_id: int = Field(foreign_key="category.id")
    category: Optional[Category] = Relationship(back_populates="products")
    scores: List["Score"] = Relationship(back_populates="product")

class Score(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    criterion_id: int = Field(foreign_key="criterion.id")
    value: float  # 0..10
    product: Optional[Product] = Relationship(back_populates="scores")