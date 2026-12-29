import pytest


def test_create_order(client, payload):
    response = client.post("/api/orders", json=payload)
    assert response.status_code == 201
    assert response.json()["unit_price"] == "19.99"
    assert response.json()["created_at"]


@pytest.mark.parametrize("field,value", [
    ("customer_name", "A"), ("product_name", "   "), ("quantity", 0), ("quantity", 100_001),
    ("unit_price", "-1"), ("unit_price", "1.999"), ("status", "lost"),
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
    assert "No orders yet" in client.get("/").text
    created = client.post("/web/orders/new", data=payload, follow_redirects=False)
    assert (created.status_code, created.headers["location"]) == (303, "/web/orders")
    for url in ("/", "/web/orders", "/web/orders/new", "/web/orders/1", "/web/orders/1/edit"):
        assert client.get(url).status_code == 200
    edited = client.post("/web/orders/1/edit", data={**payload, "quantity": 3})
    assert "59.97" in edited.text
    assert client.post("/web/orders/new", data={**payload, "quantity": "x"}).status_code == 422
    assert client.post("/web/orders/1/delete", follow_redirects=False).status_code == 303
    assert client.get("/web/orders/1").status_code == 404


@pytest.mark.parametrize("url", ["/health", "/docs", "/redoc", "/openapi.json"])
def test_service_urls(client, url):
    assert client.get(url).status_code == 200
