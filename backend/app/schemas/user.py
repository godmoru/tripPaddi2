from pydantic import BaseModel, EmailStr
from datetime import datetime, date
from typing import Optional


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    full_name: str
    phone_number: str
    role: str


class UserCreate(UserBase):
    """User creation schema."""
    password: str
    organization_id: Optional[int] = None  # Set from JWT if not provided


class UserUpdate(BaseModel):
    """User update schema."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    mfa_enabled: Optional[bool] = None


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


class DriverProfileCreate(BaseModel):
    """Driver profile creation schema."""
    user_id: int
    license_number: str
    license_expiry: date
    branch_id: Optional[int] = None
    emergency_contact: Optional[str] = None


class DriverProfileUpdate(BaseModel):
    """Driver profile update schema."""
    license_number: Optional[str] = None
    license_expiry: Optional[date] = None
    branch_id: Optional[int] = None
    emergency_contact: Optional[str] = None
    is_available: Optional[bool] = None


class DriverProfileResponse(BaseModel):
    """Driver profile response schema."""
    id: int
    user_id: int
    license_number: str
    license_expiry: date
    branch_id: Optional[int]
    emergency_contact: Optional[str]
    is_available: bool
    created_at: datetime
    user: UserResponse
    
    class Config:
        from_attributes = True
