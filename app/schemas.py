from pydantic import BaseModel, Field
from typing import List, Dict

class CriterionIn(BaseModel):
    name: str
    weight: float = Field(gt=0)

class CategoryIn(BaseModel):
    name: str
    criteria: List[CriterionIn]

class CriterionOut(CriterionIn):
    id: int

class CategoryOut(BaseModel):
    id: int
    name: str
    criteria: List[CriterionOut]

class ProductIn(BaseModel):
    name: str
    scores: Dict[str, float]  # criterion_name -> value

class ProductOut(BaseModel):
    id: int
    name: str
    scores: Dict[str, float]
    rating: float

class RankingOut(BaseModel):
    category_id: int
    ranking: List[ProductOut]