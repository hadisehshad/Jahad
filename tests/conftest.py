import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from jahad.core.database import Base, get_db
from jahad.main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    event.listen(engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine, expire_on_commit=False) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def payload(client):
    user = client.post("/api/users", json={"full_name": "Sara Ahmadi", "email": "sara@example.com"}).json()
    book = client.post("/api/books", json={"title": "Clean Code", "author": "Robert Martin",
                                           "price": "19.99", "created_by": user["id"]}).json()
    return {"user_id": user["id"], "book_id": book["id"], "quantity": 2,
            "unit_price": "19.99", "status": "pending"}


@pytest.fixture
def order(client, payload):
    return client.post("/api/orders", json=payload).json()
