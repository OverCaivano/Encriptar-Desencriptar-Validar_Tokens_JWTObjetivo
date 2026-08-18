from pydantic import BaseModel, EmailStr


class User(BaseModel):
    """User information required to create a JWT."""

    id: int
    email: EmailStr
    role: str = "USER"


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProfileResponse(BaseModel):
    id: int
    email: EmailStr
    role: str
