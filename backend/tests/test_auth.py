def test_register(client):
    response = client.post("/auth/register", json={
        "email": "new@test.com",
        "password": "password123",
        "full_name": "New User",
    })
    assert response.status_code == 201
    assert response.json()["email"] == "new@test.com"


def test_register_duplicate(client, test_user):
    response = client.post("/auth/register", json={
        "email": test_user.email,
        "password": "password123",
        "full_name": "Duplicate",
    })
    assert response.status_code == 409


def test_login(client, test_user):
    response = client.post("/auth/login", data={
        "username": test_user.email,
        "password": "testpassword123",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_wrong_password(client, test_user):
    response = client.post("/auth/login", data={
        "username": test_user.email,
        "password": "wrongpassword",
    })
    assert response.status_code == 401


def test_me_unauthorized(client):
    assert client.get("/auth/me").status_code == 401


def test_me_authorized(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
