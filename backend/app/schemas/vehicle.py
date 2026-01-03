from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class VehicleBase(BaseModel):
    """Base vehicle schema."""
    plate_number: str
    make: str
    model: str
    year: int
    vin: Optional[str] = None


class VehicleCreate(VehicleBase):
    """Vehicle creation schema."""
    organization_id: Optional[int] = None  # Set from JWT if not provided


class VehicleUpdate(BaseModel):
    """Vehicle update schema."""
    plate_number: Optional[str] = None
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    vin: Optional[str] = None
    status: Optional[str] = None


class VehicleAssignmentRequest(BaseModel):
    """Vehicle assignment schema."""
    driver_id: int


class VehicleResponse(BaseModel):
    """Vehicle response schema."""
    id: int
    plate_number: str
    make: str
    model: str
    year: int
    vin: Optional[str]
    organization_id: int
    assigned_driver_id: Optional[int]
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
