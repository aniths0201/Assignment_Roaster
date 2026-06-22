from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    github_username: Optional[str] = None


class UserResponse(UserBase):
    id: int
    github_username: Optional[str] = None
    is_active: bool
    is_verified: bool
    is_admin: bool
    oauth_provider: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
