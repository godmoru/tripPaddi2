from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class OrganizationBase(BaseModel):
    """Base organization schema."""
    name: str
    subscription_tier: str = "basic"


class OrganizationCreate(OrganizationBase):
    """Organization creation schema."""
    pass


class OrganizationUpdate(BaseModel):
    """Organization update schema."""
    name: Optional[str] = None
    reg_number: Optional[str] = None
    subscription_tier: Optional[str] = None
    is_active: Optional[bool] = None
    settings: Optional[dict] = None


class OrganizationResponse(OrganizationBase):
    """Organization response schema."""
    id: int
    is_active: bool
    settings: dict
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
