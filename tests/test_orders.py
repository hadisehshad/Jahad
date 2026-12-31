import pytest


def test_create_order(client, payload):
    response = client.post("/api/orders", json=payload)
    assert response.status_code == 201
    assert response.json()["unit_price"] == "19.99"
    assert response.json()["created_at"]


@pytest.mark.parametrize("field,value", [
    ("user_id", 999), ("book_id", "x"), ("quantity", 0), ("quantity", 100_001),
    ("unit_price", "1"), ("status", "lost"),
])
def test_reject_invalid_data(client, payload, field, value):
    assert client.post("/api/orders", json={**payload, field: value}).status_code == 422


def test_list_and_paginate(client, order):
    assert client.get("/api/orders").json() == [order]
    assert client.get("/api/orders?skip=1").json() == []


def test_get_order(client, order):
    assert client.get(f"/api/orders/{order['id']}").json() == order


def test_get_missing_order(client):
    assert client.get("/api/orders/999").status_code == 404


def test_put_requires_all_fields(client, order, payload):
    url = f"/api/orders/{order['id']}"
    assert client.put(url, json={**payload, "quantity": 5}).json()["quantity"] == 5
    del payload["status"]
    assert client.put(url, json=payload).status_code == 422


def test_patch_preserves_other_fields(client, order):
    url = f"/api/orders/{order['id']}"
    body = client.patch(url, json={"status": "paid"}).json()
    assert (body["status"], body["quantity"]) == ("paid", 2)
    assert client.patch(url, json={"quantity": None}).status_code == 422


def test_delete_order(client, order):
    url = f"/api/orders/{order['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_delete_missing_order(client):
    assert client.delete("/api/orders/999").status_code == 404


def test_web_pages_and_forms(client, payload):
    assert "هنوز سفارشی" in client.get("/").text
    payload = {**payload, "csrf_token": client.cookies["csrftoken"]}
    created = client.post("/web/orders/new", data=payload, follow_redirects=False)
    assert (created.status_code, created.headers["location"]) == (303, "/web/orders")
    for url in ("/", "/web/users", "/web/books", "/web/users/new", "/web/books/1/edit", "/web/orders", "/web/orders/new", "/web/orders/1", "/web/orders/1/edit"):
        assert client.get(url).status_code == 200
    edited = client.post("/web/orders/1/edit", data={**payload, "quantity": 3})
    assert "59.97" in edited.text
    assert client.post("/web/orders/new", data={**payload, "quantity": "x"}).status_code == 422
    assert client.post("/web/orders/1/delete", data={"csrf_token": payload["csrf_token"]},
                       follow_redirects=False).status_code == 303
    assert client.get("/web/orders/1").status_code == 404


@pytest.mark.parametrize("url", ["/health", "/docs", "/redoc", "/openapi.json"])
def test_service_urls(client, url):
    assert client.get(url).status_code == 200


def test_conflicts(client, order, payload):
    assert client.post("/api/orders", json=payload).status_code == 409
    assert client.delete(f"/api/users/{payload['user_id']}").status_code == 409
    assert client.delete(f"/api/books/{payload['book_id']}").status_code == 409
    duplicate = {"full_name": "Other", "email": "SARA@example.com"}
    assert client.post("/api/users", json=duplicate).status_code == 409


@pytest.mark.parametrize("kind,body", [
    ("users", {"full_name": "Ali", "email": "bad"}),
    ("books", {"title": "Book", "author": "Author", "price": "1", "publication_year": 2000, "created_by": 999}),
])
def test_invalid_users_and_books(client, kind, body):
    assert client.post(f"/api/{kind}", json=body).status_code == 422


def test_user_and_book_crud(client, payload):
    user = client.post("/api/users", json={"full_name": "Reza", "email": "reza@example.com"}).json()
    url = f"/api/users/{user['id']}"
    assert client.get(url).status_code == 200
    assert client.patch(url, json={"full_name": "Reza K"}).json()["full_name"] == "Reza K"
    assert client.put(url, json={"full_name": "Reza", "email": "r@example.com"}).status_code == 200
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert len(client.get("/api/books").json()) == 1
    client.get("/web/users/new")
    form = {"full_name": "Mina", "email": "mina@example.com", "csrf_token": client.cookies["csrftoken"]}
    assert client.post("/web/users/new", data=form, follow_redirects=False).status_code == 303


def test_idempotent_order(client, payload):
    headers = {"Idempotency-Key": "abc"}
    first = client.post("/api/orders", json=payload, headers=headers)
    second = client.post("/api/orders", json=payload, headers=headers)
    assert (first.status_code, second.status_code) == (201, 201)
    assert first.json() == second.json()
    assert second.headers["Idempotent-Replayed"] == "true"
    assert len(client.get("/api/orders").json()) == 1
    changed = {**payload, "quantity": 9}
    assert client.post("/api/orders", json=changed, headers=headers).status_code == 422


@pytest.mark.parametrize("kind,body", [
    ("users", {"full_name": "Nima", "email": "nima@example.com"}),
    ("books", {"title": "Dune", "author": "Herbert", "price": "5", "publication_year": 1965, "created_by": 1}),
])
def test_idempotent_user_and_book(client, payload, kind, body):
    headers = {"Idempotency-Key": "xyz"}
    first = client.post(f"/api/{kind}", json=body, headers=headers)
    second = client.post(f"/api/{kind}", json=body, headers=headers)
    assert first.status_code == second.status_code == 201
    assert first.json() == second.json()


@pytest.mark.parametrize("url", ["/web/users/new", "/web/books/new", "/web/orders/new", "/web/orders/1/delete"])
def test_reject_missing_or_wrong_csrf_token(client, url):
    client.get("/")
    assert client.post(url).status_code == 403
    assert client.post(url, data={"csrf_token": "wrong"}).status_code == 403


def test_price_comes_from_book(client, order, payload):
    assert order["unit_price"] == "19.99"
    url = f"/api/orders/{order['id']}"
    client.patch(f"/api/books/{payload['book_id']}", json={"price": "30"})
    assert client.patch(url, json={"quantity": 3}).json()["unit_price"] == "19.99"


@pytest.mark.parametrize("year", [0, 2101, "abc"])
def test_reject_invalid_publication_year(client, payload, year):
    url = f"/api/books/{payload['book_id']}"
    assert client.patch(url, json={"publication_year": year}).status_code == 422


def test_book_form_lists_users(client, payload):
    page = client.get("/web/books/1/edit").text
    assert '<select name="created_by"' in page
    assert "Sara Ahmadi" in page
