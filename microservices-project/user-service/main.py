from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserResponse
from security import get_current_user
from services.user_service import UserService

Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Service", version="2.0.0")

user_service = UserService(UserRepository())


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "User Service Running"}


@app.post("/users", response_model=UserResponse)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UserResponse:
    return user_service.create(db, user)


@app.get("/users", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> list[UserResponse]:
    return user_service.get_all(db)


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UserResponse:
    return user_service.get_by_id(db, user_id)


@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    updated_user: UserCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UserResponse:
    return user_service.update(db, user_id, updated_user)


@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict[str, str]:
    user_service.delete(db, user_id)
    return {"message": "Usuario eliminado correctamente"}
