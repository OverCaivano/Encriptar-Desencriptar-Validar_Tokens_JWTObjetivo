from typing import Any

from fastapi import FastAPI, Header, HTTPException

from jwt_service import JwtService
from schemas.auth import (
    LoginRequest,
    ProfileResponse,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from services.auth_service import AuthService
from services.password_hasher import PasswordHasher

app = FastAPI(
    title="Auth Service",
    description="Microservicio de autenticación",
    version="3.0.0",
)

jwt_service = JwtService()
auth_service = AuthService(PasswordHasher(), jwt_service)


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Auth Service funcionando correctamente"}


@app.post("/create-user", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate) -> dict[str, str | int]:
    return auth_service.create_user(data)


@app.post("/login", response_model=TokenResponse)
def login(data: LoginRequest) -> TokenResponse:
    return TokenResponse(access_token=auth_service.login(data))


@app.get("/api/auth/profile", response_model=ProfileResponse)
def profile(
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Return authenticated user information from a verified JWT."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Token requerido")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Formato de token inválido")

    try:
        payload = jwt_service.verify_token(token)
    except ValueError as exc:
        detail = "Token expirado" if str(exc) == "Token expirado" else "Token inválido"
        raise HTTPException(status_code=401, detail=detail) from exc

    return {
        "id": payload["id"],
        "email": payload["email"],
        "role": payload["role"],
    }
