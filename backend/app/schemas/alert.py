from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AlertCreate(BaseModel):
    """Alert creation schema."""
    journey_id: int
    alert_type: str  # SECURITY, VEHICLE_ISSUE, EMERGENCY, INFO
    severity: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    title: str
    description: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class AlertUpdate(BaseModel):
    """Alert update schema."""
    status: Optional[str] = None  # OPEN, ACKNOWLEDGED, RESOLVED
    description: Optional[str] = None


class AlertResponse(BaseModel):
    """Alert response schema."""
    id: int
    journey_id: int
    reported_by: int
    alert_type: str
    severity: str
    title: str
    description: Optional[str]
    status: str
    escalated_to: list[int]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    
    class Config:
        from_attributes = True
