import pytest
from fastapi.testclient import TestClient

from main import app, auth_service


@pytest.fixture(autouse=True)
def reset_users():
    auth_service._users.clear()


@pytest.fixture()
def client():
    return TestClient(app)


def test_create_user_endpoint(client):
    response = client.post(
        "/create-user",
        json={
            "name": "Usuario API",
            "email": "api@test.com",
            "password": "123456",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Usuario API"
    assert body["email"] == "api@test.com"
    assert "password" not in body


def test_login_endpoint_returns_bearer_token(client):
    client.post(
        "/create-user",
        json={
            "name": "Usuario API",
            "email": "api@test.com",
            "password": "123456",
        },
    )

    response = client.post(
        "/login",
        json={
            "email": "api@test.com",
            "password": "123456",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["access_token"].count(".") == 2


def test_login_endpoint_rejects_invalid_credentials(client):
    client.post(
        "/create-user",
        json={
            "name": "Usuario API",
            "email": "api@test.com",
            "password": "123456",
        },
    )

    response = client.post(
        "/login",
        json={
            "email": "api@test.com",
            "password": "incorrecta",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Credenciales inválidas"


def test_create_user_validates_required_fields(client):
    response = client.post(
        "/create-user",
        json={
            "email": "api@test.com",
            "password": "123456",
        },
    )

    assert response.status_code == 422
