import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-only-secret-key-at-least-32-chars"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from jahad.core.database import Base, get_db
from jahad.core.security import create_token, hash_password
from jahad.main import app
from jahad.models.user import User


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    event.listen(engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine, expire_on_commit=False) as session:
            yield session

    with Session(engine) as session:
        session.add(User(id=1, full_name="Admin", email="admin@example.com", role="admin",
                         password_hash=hash_password("admin-password")))
        session.commit()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        test_client.headers["Authorization"] = f"Bearer {create_token(1)}"
        test_client.cookies.set("session", create_token(1))
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def payload(client):
    user = client.post("/api/users", json={"full_name": "Sara Ahmadi", "email": "sara@example.com"}).json()
    book = client.post("/api/books", json={"title": "Clean Code", "author": "Robert Martin",
                                           "price": "19.99", "publication_year": 2008, "created_by": user["id"]}).json()
    return {"user_id": user["id"], "book_id": book["id"], "quantity": 2, "status": "pending"}


@pytest.fixture
def order(client, payload):
    return client.post("/api/orders", json=payload).json()
