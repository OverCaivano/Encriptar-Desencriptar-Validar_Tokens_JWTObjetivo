from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from jwt_service import ALGORITHM, SECRET_KEY, JwtService
from main import app, auth_service


@pytest.fixture(autouse=True)
def reset_users():
    auth_service._users.clear()


@pytest.fixture()
def client():
    return TestClient(app)


def test_profile_returns_verified_user_data(client):
    token = JwtService().generate_token(
        {"id": 1, "email": "test@mail.com", "role": "USER"}
    )

    response = client.get(
        "/api/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "email": "test@mail.com",
        "role": "USER",
    }


def test_profile_requires_bearer_token(client):
    response = client.get("/api/auth/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token requerido"


def test_profile_rejects_invalid_token(client):
    response = client.get(
        "/api/auth/profile",
        headers={"Authorization": "Bearer token-invalido"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido"


def test_login_token_contains_profile_claims(client):
    create = client.post(
        "/create-user",
        json={
            "name": "Usuario JWT",
            "email": "jwt@test.com",
            "password": "123456",
        },
    )
    assert create.status_code == 201

    login = client.post(
        "/login",
        json={
            "email": "jwt@test.com",
            "password": "123456",
        },
    )
    assert login.status_code == 200

    payload = jwt.decode(
        login.json()["access_token"],
        SECRET_KEY,
        algorithms=[ALGORITHM],
    )

    assert payload["id"] == 1
    assert payload["email"] == "jwt@test.com"
    assert payload["role"] == "USER"
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()
