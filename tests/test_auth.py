import pytest

PASSWORD = "secret-password"


@pytest.fixture
def user_headers(client):
    body = {"full_name": "Normal User", "email": "user@example.com", "password": PASSWORD}
    assert client.post("/api/auth/register", json=body).status_code == 201
    form = {"username": "user@example.com", "password": PASSWORD}
    token = client.post("/api/auth/token", data=form).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_requires_login(client):
    client.headers.pop("Authorization")
    client.cookies.clear()
    assert client.get("/api/orders").status_code == 401
    response = client.get("/web/orders", follow_redirects=False)
    assert (response.status_code, response.headers["location"]) == (303, "/login")


def test_cookie_does_not_open_api(client):
    client.headers.pop("Authorization")
    assert client.get("/api/orders").status_code == 401


def test_user_is_limited(client, order, payload, user_headers):
    url = f"/api/orders/{order['id']}"
    assert client.get("/api/users", headers=user_headers).status_code == 403
    assert client.delete(f"/api/books/{payload['book_id']}", headers=user_headers).status_code == 403
    assert client.get(url, headers=user_headers).status_code == 404
    assert client.get("/api/orders", headers=user_headers).json() == []
    body = {"book_id": payload["book_id"], "quantity": 1}
    paid = client.post("/api/orders", json={**body, "status": "paid"}, headers=user_headers)
    assert paid.status_code == 403
    own = client.post("/api/orders", json=body, headers=user_headers)
    assert own.status_code == 201
    url = f"/api/orders/{own.json()['id']}"
    assert client.patch(url, json={"status": "paid"}, headers=user_headers).status_code == 403
    assert client.patch(url, json={"status": "cancelled"}, headers=user_headers).status_code == 200


def test_web_register_login_logout(client):
    client.cookies.clear()
    client.get("/register")
    token = client.cookies["csrftoken"]
    form = {"full_name": "Web User", "email": "web@example.com", "password": PASSWORD,
            "csrf_token": token}
    assert client.post("/register", data=form, follow_redirects=False).status_code == 303
    for url in ("/", "/web/books", "/web/orders", "/web/orders/new"):
        assert client.get(url).status_code == 200
    assert client.get("/web/users").status_code == 403
    client.post("/logout", data={"csrf_token": token})
    assert client.get("/", follow_redirects=False).status_code == 303
    assert client.post("/login", data={**form, "password": "wrong"}).status_code == 401
    assert client.post("/login", data=form, follow_redirects=False).status_code == 303
