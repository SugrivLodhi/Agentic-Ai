from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.recruiter
    organization_id: UUID | None = None


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=255)
    username: str | None = Field(default=None, min_length=3, max_length=100)
    phone: str | None = None
    avatar_url: str | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    username: str | None
    full_name: str
    role: UserRole
    organization_id: UUID | None
    is_active: bool
    is_verified: bool
    is_superuser: bool
    avatar_url: str | None
    phone: str | None
    last_login_at: datetime | None
    email_verified_at: datetime | None
    created_at: datetime
    updated_at: datetime


class UserInDB(UserResponse):
    hashed_password: str
    refresh_token_hash: str | None


class InviteUserRequest(BaseModel):
    email: EmailStr
    role: UserRole = UserRole.recruiter
    full_name: str = Field(min_length=2, max_length=255, default="Invited User")


class UserListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime
