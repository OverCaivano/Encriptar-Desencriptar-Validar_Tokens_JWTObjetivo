from datetime import datetime, timezone

import jwt

import jwt_handler


def test_builder_creates_jwt_with_expected_claims():
    token = (
        jwt_handler.JwtBuilder()
        .with_subject("1")
        .with_email("prueba@test.com")
        .with_expiration(30)
        .build()
    )

    payload = jwt.decode(
        token,
        jwt_handler.SECRET_KEY,
        algorithms=[jwt_handler.ALGORITHM],
    )

    assert payload["sub"] == "1"
    assert payload["email"] == "prueba@test.com"
    assert "exp" in payload


def test_create_access_token_includes_subject_and_email():
    token = jwt_handler.create_access_token(
        {"sub": 1, "email": "prueba@test.com"}
    )

    payload = jwt.decode(
        token,
        jwt_handler.SECRET_KEY,
        algorithms=[jwt_handler.ALGORITHM],
    )

    assert payload["sub"] == "1"
    assert payload["email"] == "prueba@test.com"


def test_create_access_token_contains_future_expiration():
    token = jwt_handler.create_access_token(
        {"sub": "1", "email": "prueba@test.com"}
    )

    payload = jwt.decode(
        token,
        jwt_handler.SECRET_KEY,
        algorithms=[jwt_handler.ALGORITHM],
    )

    expiration = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    assert expiration > datetime.now(timezone.utc)
