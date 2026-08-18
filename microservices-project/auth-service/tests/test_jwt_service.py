from datetime import datetime, timedelta, timezone

import jwt
import pytest

from jwt_service import ALGORITHM, SECRET_KEY, JwtService
from schemas.auth import User


@pytest.fixture()
def service():
    return JwtService()


@pytest.fixture()
def user():
    return User(id=1, email="test@mail.com", role="USER")


def test_token_can_be_generated(service, user):
    token = service.generate_token(user)
    assert isinstance(token, str)
    assert token.count(".") == 2


def test_generated_token_has_user_email(service, user):
    payload = jwt.decode(token := service.generate_token(user), SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["email"] == "test@mail.com"


def test_generated_token_has_user_id(service, user):
    payload = jwt.decode(service.generate_token(user), SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["id"] == 1


def test_generated_token_has_role(service, user):
    payload = jwt.decode(service.generate_token(user), SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["role"] == "USER"


def test_generated_token_has_one_hour_expiration(service, user):
    before = datetime.now(timezone.utc) + timedelta(minutes=59)
    after = datetime.now(timezone.utc) + timedelta(minutes=61)
    payload = jwt.decode(service.generate_token(user), SECRET_KEY, algorithms=[ALGORITHM])
    expiration = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    assert "exp" in payload
    assert before < expiration < after


def test_valid_token_verifies(service, user):
    token = service.generate_token(user)
    payload = service.verify_token(token)
    assert payload["id"] == 1
    assert payload["email"] == "test@mail.com"
    assert payload["role"] == "USER"


def test_modified_token_is_rejected(service, user):
    token = service.generate_token(user)
    header, payload, signature = token.split(".")
    replacement = "A" if signature[0] != "A" else "B"
    modified = ".".join([header, payload, replacement + signature[1:]])

    with pytest.raises(ValueError, match="Token inválido"):
        service.verify_token(modified)


def test_expired_token_is_rejected(service, user):
    expired = jwt.encode(
        {
            "id": user.id,
            "email": str(user.email),
            "role": user.role,
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    with pytest.raises(ValueError, match="Token expirado"):
        service.verify_token(expired)


def test_token_signed_with_another_secret_is_rejected(service, user):
    other_secret = "another-secret-key-for-tests-32-chars"
    token = jwt.encode(
        {
            "id": user.id,
            "email": str(user.email),
            "role": user.role,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        },
        other_secret,
        algorithm=ALGORITHM,
    )

    with pytest.raises(ValueError, match="Token inválido"):
        service.verify_token(token)


def test_token_can_be_decoded_and_information_read(service, user):
    token = service.generate_token(user)
    payload = service.decode_token(token)

    assert payload is not None
    assert payload["id"] == 1
    assert payload["email"] == "test@mail.com"
    assert payload["role"] == "USER"
    assert "exp" in payload


def test_decode_invalid_token_returns_none(service):
    assert service.decode_token("token-invalido") is None


def test_decode_does_not_verify_signature(service, user):
    token = service.generate_token(user)
    header, payload, signature = token.split(".")
    replacement = "A" if signature[0] != "A" else "B"
    modified = ".".join([header, payload, replacement + signature[1:]])

    decoded = service.decode_token(modified)

    assert decoded is not None
    assert decoded["email"] == "test@mail.com"
