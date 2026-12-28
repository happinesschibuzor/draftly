"""Integration tests for authentication endpoints."""


def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@test.com",
            "full_name": "New User",
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "newuser@test.com"
    assert data["user"]["full_name"] == "New User"


def test_register_duplicate_email(client, user_accounts):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "owner@test.com",
            "full_name": "Duplicate User",
            "password": "AnotherPass123!",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered"


def test_login_success(client, user_accounts):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "owner@test.com",
            "password": "OwnerPass123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["user"]["email"] == "owner@test.com"


def test_login_with_wrong_password(client, user_accounts):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "owner@test.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_with_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@test.com",
            "password": "UnknownPass123!",
        },
    )

    assert response.status_code == 401


def test_get_current_user(client, user_accounts):
    response = client.get(
        "/api/v1/auth/me",
        headers=user_accounts["owner"]["headers"],
    )

    assert response.status_code == 200
    assert response.json()["email"] == "owner@test.com"
    assert response.json()["full_name"] == "Test Owner"


def test_get_current_user_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
