"""JWT authentication utilities for the microservice.

The auth service signs tokens and the protected services only validate them.
The current JWT format contains id, email and role. For compatibility with
older tokens from the previous practical work, sub is also accepted.
"""

import os
from typing import Any

import jwt
from fastapi import Header, HTTPException

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY no está configurada")


class TokenValidator:
    """Encapsulates JWT validation so route handlers do not know its details."""

    def validate(self, token: str) -> dict[str, Any]:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except jwt.ExpiredSignatureError as exc:
            raise HTTPException(status_code=401, detail="Token expirado") from exc
        except jwt.InvalidTokenError as exc:
            raise HTTPException(status_code=401, detail="Token inválido") from exc

        if not (payload.get("id") or payload.get("sub")) or not payload.get("email"):
            raise HTTPException(
                status_code=401,
                detail="El token no contiene la información requerida",
            )
        return payload


_validator = TokenValidator()


def get_current_user(
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """FastAPI dependency used by every protected endpoint."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Token requerido")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Formato de token inválido")

    return _validator.validate(token)
