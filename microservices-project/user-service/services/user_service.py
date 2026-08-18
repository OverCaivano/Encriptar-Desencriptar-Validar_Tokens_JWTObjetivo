from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import User
from repositories.user_repository import UserRepository
from schemas.user import UserCreate


class UserService:
    """Business rules for the User Service."""

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def create(self, db: Session, data: UserCreate) -> User:
        if self.repository.get_by_email(db, str(data.email)):
            raise HTTPException(status_code=409, detail="El usuario ya existe")

        return self.repository.create(
            db,
            User(name=data.name, email=str(data.email), password=data.password),
        )

    def get_all(self, db: Session) -> list[User]:
        return self.repository.get_all(db)

    def get_by_id(self, db: Session, user_id: int) -> User:
        user = self.repository.get_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return user

    def update(self, db: Session, user_id: int, data: UserCreate) -> User:
        user = self.get_by_id(db, user_id)
        user.name = data.name
        user.email = str(data.email)
        user.password = data.password
        return self.repository.update(db, user)

    def delete(self, db: Session, user_id: int) -> None:
        user = self.get_by_id(db, user_id)
        self.repository.delete(db, user)
