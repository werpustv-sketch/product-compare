import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
import os, tempfile

@pytest.fixture
def client(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path}")
    import importlib, app.db, app.main
    importlib.reload(app.db)
    importlib.reload(app.main)
    app.db.init_db()
    from app.main import app as fastapi_app
    with TestClient(fastapi_app) as c:
        yield c

def make_category(client):
    r = client.post("/categories", json={
        "name": "Ноутбуки",
        "criteria": [
            {"name": "цена", "weight": 2},
            {"name": "вес", "weight": 1},
        ],
    })
    assert r.status_code == 201
    return r.json()

def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}

def test_create_and_get_category(client):
    c = make_category(client)
    assert c["name"] == "Ноутбуки"
    assert len(c["criteria"]) == 2
    assert client.get(f"/categories/{c['id']}").status_code == 200

def test_add_product_and_rating(client):
    c = make_category(client)
    r = client.post(f"/categories/{c['id']}/products",
                    json={"name": "A", "scores": {"цена": 8, "вес": 4}})
    assert r.status_code == 201
    # (2*8 + 1*4) / 3 = 6.667
    assert r.json()["rating"] == pytest.approx(6.667, abs=0.01)

def test_reject_wrong_criteria(client):
    c = make_category(client)
    r = client.post(f"/categories/{c['id']}/products",
                    json={"name": "X", "scores": {"цена": 5}})
    assert r.status_code == 400

def test_reject_out_of_range(client):
    c = make_category(client)
    r = client.post(f"/categories/{c['id']}/products",
                    json={"name": "X", "scores": {"цена": 11, "вес": 5}})
    assert r.status_code == 400

def test_ranking_order(client):
    c = make_category(client)
    client.post(f"/categories/{c['id']}/products",
                json={"name": "cheap", "scores": {"цена": 9, "вес": 3}})
    client.post(f"/categories/{c['id']}/products",
                json={"name": "light", "scores": {"цена": 3, "вес": 9}})
    r = client.get(f"/categories/{c['id']}/ranking")
    names = [p["name"] for p in r.json()["ranking"]]
    assert names == ["cheap", "light"]

def test_delete_category(client):
    c = make_category(client)
    assert client.delete(f"/categories/{c['id']}").status_code == 204
    assert client.get(f"/categories/{c['id']}").status_code == 404