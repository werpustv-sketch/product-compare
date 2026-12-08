from typing import List
from sqlmodel import Session, select
from fastapi import HTTPException
from .models import Category, Criterion, Product, Score
from .schemas import CategoryIn, ProductIn, ProductOut, RankingOut, CategoryOut, CriterionOut

def create_category(session: Session, data: CategoryIn) -> CategoryOut:
    cat = Category(name=data.name)
    session.add(cat)
    session.commit()
    session.refresh(cat)
    for c in data.criteria:
        session.add(Criterion(name=c.name, weight=c.weight, category_id=cat.id))
    session.commit()
    session.refresh(cat)
    return _category_out(session, cat.id)

def _category_out(session: Session, cat_id: int) -> CategoryOut:
    cat = session.get(Category, cat_id)
    if not cat:
        raise HTTPException(404, "Category not found")
    crits = session.exec(select(Criterion).where(Criterion.category_id == cat_id)).all()
    return CategoryOut(
        id=cat.id, name=cat.name,
        criteria=[CriterionOut(id=c.id, name=c.name, weight=c.weight) for c in crits],
    )

def list_categories(session: Session) -> List[CategoryOut]:
    ids = session.exec(select(Category.id)).all()
    return [_category_out(session, i) for i in ids]

def get_category(session: Session, cat_id: int) -> CategoryOut:
    return _category_out(session, cat_id)

def delete_category(session: Session, cat_id: int) -> None:
    cat = session.get(Category, cat_id)
    if not cat:
        raise HTTPException(404, "Category not found")
    for p in session.exec(select(Product).where(Product.category_id == cat_id)).all():
        for s in session.exec(select(Score).where(Score.product_id == p.id)).all():
            session.delete(s)
        session.delete(p)
    for c in session.exec(select(Criterion).where(Criterion.category_id == cat_id)).all():
        session.delete(c)
    session.delete(cat)
    session.commit()

def add_product(session: Session, cat_id: int, data: ProductIn) -> ProductOut:
    cat = session.get(Category, cat_id)
    if not cat:
        raise HTTPException(404, "Category not found")
    crits = session.exec(select(Criterion).where(Criterion.category_id == cat_id)).all()
    by_name = {c.name: c for c in crits}
    if set(by_name.keys()) != set(data.scores.keys()):
        raise HTTPException(400, "Scores must match category criteria exactly")
    for v in data.scores.values():
        if not (0 <= v <= 10):
            raise HTTPException(400, "Scores must be in [0,10]")
    product = Product(name=data.name, category_id=cat_id)
    session.add(product)
    session.commit()
    session.refresh(product)
    for name, val in data.scores.items():
        session.add(Score(product_id=product.id, criterion_id=by_name[name].id, value=val))
    session.commit()
    session.refresh(product)
    return _product_out(session, product.id)

def _product_out(session: Session, product_id: int) -> ProductOut:
    p = session.get(Product, product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    crits = {c.id: c for c in session.exec(select(Criterion).where(Criterion.category_id == p.category_id)).all()}
    scores = session.exec(select(Score).where(Score.product_id == product_id)).all()
    by_name = {crits[s.criterion_id].name: s.value for s in scores}
    total_w = sum(c.weight for c in crits.values()) or 1.0
    rating = sum(crits[s.criterion_id].weight * s.value for s in scores) / total_w
    return ProductOut(id=p.id, name=p.name, scores=by_name, rating=round(rating, 3))

def list_products(session: Session, cat_id: int) -> List[ProductOut]:
    get_category(session, cat_id)
    ids = session.exec(select(Product.id).where(Product.category_id == cat_id)).all()
    return [_product_out(session, i) for i in ids]

def ranking(session: Session, cat_id: int) -> RankingOut:
    items = list_products(session, cat_id)
    items.sort(key=lambda x: x.rating, reverse=True)
    return RankingOut(category_id=cat_id, ranking=items)

def delete_product(session: Session, cat_id: int, pid: int) -> None:
    p = session.get(Product, pid)
    if not p or p.category_id != cat_id:
        raise HTTPException(404, "Product not found")
    for s in session.exec(select(Score).where(Score.product_id == pid)).all():
        session.delete(s)
    session.delete(p)
    session.commit()