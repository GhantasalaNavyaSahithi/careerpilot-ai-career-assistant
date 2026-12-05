def test_register_login_me(client):
    r = client.post("/api/auth/register", json={"full_name": "Ravi K", "email": "ravi@example.com", "password": "password123"})
    assert r.status_code == 201
    assert client.post("/api/auth/login", json={"email": "ravi@example.com", "password": "password123"}).status_code == 200
    token = r.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["email"] == "ravi@example.com"


def test_duplicate_email_rejected(client):
    body = {"full_name": "A B", "email": "dup@example.com", "password": "password123"}
    assert client.post("/api/auth/register", json=body).status_code == 201
    assert client.post("/api/auth/register", json=body).status_code == 409


def test_wrong_password(client):
    client.post("/api/auth/register", json={"full_name": "A B", "email": "x@example.com", "password": "password123"})
    assert client.post("/api/auth/login", json={"email": "x@example.com", "password": "wrongpass1"}).status_code == 401


def test_protected_route_requires_token(client):
    assert client.get("/api/users/me").status_code == 401
