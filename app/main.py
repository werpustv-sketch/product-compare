from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from typing import List
from .db import init_db, get_session
from . import crud
from .schemas import CategoryIn, CategoryOut, ProductIn, ProductOut, RankingOut

app = FastAPI(title="Product Compare API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешает запросы с любых сайтов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, s: Session = Depends(get_session)):
    return crud.create_category(s, data)

@app.get("/categories", response_model=List[CategoryOut])
def list_categories(s: Session = Depends(get_session)):
    return crud.list_categories(s)

@app.get("/categories/{cat_id}", response_model=CategoryOut)
def get_category(cat_id: int, s: Session = Depends(get_session)):
    return crud.get_category(s, cat_id)

@app.delete("/categories/{cat_id}", status_code=204)
def delete_category(cat_id: int, s: Session = Depends(get_session)):
    crud.delete_category(s, cat_id)

@app.post("/categories/{cat_id}/products", response_model=ProductOut, status_code=201)
def add_product(cat_id: int, data: ProductIn, s: Session = Depends(get_session)):
    return crud.add_product(s, cat_id, data)

@app.get("/categories/{cat_id}/products", response_model=List[ProductOut])
def list_products(cat_id: int, s: Session = Depends(get_session)):
    return crud.list_products(s, cat_id)

@app.get("/categories/{cat_id}/ranking", response_model=RankingOut)
def ranking(cat_id: int, s: Session = Depends(get_session)):
    return crud.ranking(s, cat_id)

@app.delete("/categories/{cat_id}/products/{pid}", status_code=204)
def delete_product(cat_id: int, pid: int, s: Session = Depends(get_session)):
    crud.delete_product(s, cat_id, pid)
