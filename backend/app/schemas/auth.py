from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class LoginRequest(BaseModel):
    """Login request schema."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""
    refresh_token: str


class RegisterOrganizationRequest(BaseModel):
    """Organization registration schema."""
    organization_name: str
    admin_email: EmailStr
    admin_password: str
    admin_full_name: str
    admin_phone_number: str


class UserResponse(BaseModel):
    """User response schema."""
    id: int
    email: str
    full_name: str
    phone_number: str
    role: str
    organization_id: int
    is_active: bool
    mfa_enabled: bool
    last_login: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True
