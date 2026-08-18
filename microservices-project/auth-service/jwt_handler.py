"""JWT creation separated from the authentication endpoints."""

from datetime import datetime, timedelta, timezone
import os
from typing import Any

import jwt

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY no está configurada")


class JwtBuilder:
    """Builder for JWT claims.

    Keeping token construction in one class avoids coupling route handlers
    to JWT implementation details.
    """

    def __init__(self) -> None:
        self._claims: dict[str, Any] = {}

    def with_subject(self, subject: str) -> "JwtBuilder":
        self._claims["sub"] = subject
        return self

    def with_email(self, email: str) -> "JwtBuilder":
        self._claims["email"] = email
        return self

    def with_expiration(self, minutes: int) -> "JwtBuilder":
        self._claims["exp"] = (
            datetime.now(timezone.utc) + timedelta(minutes=minutes)
        )
        return self

    def build(self) -> str:
        return jwt.encode(self._claims, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(data: dict[str, Any]) -> str:
    """Public factory kept for a small, easy-to-use API."""
    builder = JwtBuilder()
    if "sub" in data:
        builder.with_subject(str(data["sub"]))
    if "email" in data:
        builder.with_email(str(data["email"]))
    return builder.with_expiration(ACCESS_TOKEN_EXPIRE_MINUTES).build()
