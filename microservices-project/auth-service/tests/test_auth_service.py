import pytest
from fastapi import HTTPException

from schemas.auth import LoginRequest, UserCreate


def test_create_user_stores_hashed_password(auth_service):
    user = auth_service.create_user(
        UserCreate(
            name="Usuario Prueba",
            email="prueba@test.com",
            password="123456",
        )
    )

    assert user["id"] == 1
    assert user["name"] == "Usuario Prueba"
    assert user["email"] == "prueba@test.com"
    assert user["password"] != "123456"
    assert str(user["password"]).startswith("pbkdf2_sha256$")


def test_create_user_rejects_duplicate_email(auth_service):
    data = UserCreate(
        name="Usuario Prueba",
        email="prueba@test.com",
        password="123456",
    )
    auth_service.create_user(data)

    with pytest.raises(HTTPException) as error:
        auth_service.create_user(data)

    assert error.value.status_code == 409
    assert error.value.detail == "El usuario ya existe"


def test_login_returns_valid_jwt(auth_service):
    auth_service.create_user(
        UserCreate(
            name="Usuario Prueba",
            email="prueba@test.com",
            password="123456",
        )
    )

    token = auth_service.login(
        LoginRequest(email="prueba@test.com", password="123456")
    )

    assert isinstance(token, str)
    assert token.count(".") == 2


def test_login_rejects_wrong_password(auth_service):
    auth_service.create_user(
        UserCreate(
            name="Usuario Prueba",
            email="prueba@test.com",
            password="123456",
        )
    )

    with pytest.raises(HTTPException) as error:
        auth_service.login(
            LoginRequest(email="prueba@test.com", password="incorrecta")
        )

    assert error.value.status_code == 401
    assert error.value.detail == "Credenciales inválidas"


def test_login_rejects_unknown_user(auth_service):
    with pytest.raises(HTTPException) as error:
        auth_service.login(
            LoginRequest(email="noexiste@test.com", password="123456")
        )

    assert error.value.status_code == 401
    assert error.value.detail == "Credenciales inválidas"
