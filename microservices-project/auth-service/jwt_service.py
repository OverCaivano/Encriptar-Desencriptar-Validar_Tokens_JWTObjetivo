"""JWT service for generation, verification and decoding.

This module implements the requirements of the practical assignment:
- generate a one-hour JWT with id, email and role;
- verify signature and expiration;
- decode the payload without trusting it as authenticated data.
"""

from datetime import datetime, timedelta, timezone
import os
from typing import Any, Mapping

import jwt

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 1

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY no está configurada")


class JwtService:
    """Centralizes JWT generation, verification and decoding."""

    def __init__(
        self,
        secret_key: str | None = None,
        algorithm: str = ALGORITHM,
        expiration_hours: int = ACCESS_TOKEN_EXPIRE_HOURS,
    ) -> None:
        self._secret_key = secret_key or SECRET_KEY
        self._algorithm = algorithm
        self._expiration_hours = expiration_hours

    def generate_token(self, user: Mapping[str, Any] | Any) -> str:
        """Generate a signed token containing id, email, role and exp."""
        user_id = self._get_user_value(user, "id")
        email = self._get_user_value(user, "email")
        role = self._get_user_value(user, "role")

        expiration = datetime.now(timezone.utc) + timedelta(
            hours=self._expiration_hours
        )
        payload = {
            "id": int(user_id),
            "email": str(email),
            "role": str(role),
            "exp": expiration,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    def verify_token(self, token: str) -> dict[str, Any]:
        """Verify signature and expiration and return trusted JWT claims."""
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
            )
        except jwt.ExpiredSignatureError as exc:
            raise ValueError("Token expirado") from exc
        except jwt.InvalidTokenError as exc:
            raise ValueError("Token inválido") from exc

        if not all(key in payload for key in ("id", "email", "role", "exp")):
            raise ValueError("El token no contiene la información requerida")

        return payload

    def decode_token(self, token: str) -> dict[str, Any] | None:
        """Decode the payload without validating its signature or expiration.

        Decoding is useful for reading token contents, but the returned data
        must not be treated as authenticated until verify_token succeeds.
        """
        try:
            payload = jwt.decode(
                token,
                options={
                    "verify_signature": False,
                    "verify_exp": False,
                },
                algorithms=[self._algorithm],
            )
        except jwt.InvalidTokenError:
            return None

        return payload

    @staticmethod
    def _get_user_value(user: Mapping[str, Any] | Any, name: str) -> Any:
        if isinstance(user, Mapping):
            if name not in user:
                raise ValueError(f"El usuario no contiene '{name}'")
            return user[name]

        if not hasattr(user, name):
            raise ValueError(f"El usuario no contiene '{name}'")
        return getattr(user, name)
