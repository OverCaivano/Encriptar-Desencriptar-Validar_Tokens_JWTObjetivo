from fastapi import HTTPException

from jwt_service import JwtService
from schemas.auth import LoginRequest, UserCreate, User
from services.password_hasher import PasswordHasher


class AuthService:
    """Authentication use cases.

    Users are intentionally stored in memory because the assignment allows it.
    Passwords are never kept in plaintext.
    """

    def __init__(
        self,
        password_hasher: PasswordHasher,
        jwt_service: JwtService | None = None,
    ) -> None:
        self._users: dict[str, dict[str, str | int]] = {}
        self._password_hasher = password_hasher
        self._jwt_service = jwt_service or JwtService()

    def create_user(self, data: UserCreate) -> dict[str, str | int]:
        email = str(data.email)
        if email in self._users:
            raise HTTPException(status_code=409, detail="El usuario ya existe")

        user_id = len(self._users) + 1
        self._users[email] = {
            "id": user_id,
            "name": data.name,
            "email": email,
            "role": "USER",
            "password": self._password_hasher.hash(data.password),
        }
        return self._users[email]

    def login(self, data: LoginRequest) -> str:
        user = self._users.get(str(data.email))
        if not user or not self._password_hasher.verify(
            data.password, str(user["password"])
        ):
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        return self._jwt_service.generate_token(
            User(
                id=int(user["id"]),
                email=str(user["email"]),
                role=str(user["role"]),
            )
        )
