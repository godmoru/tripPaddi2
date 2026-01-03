from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class LocationUpdate(BaseModel):
    """Location update schema."""
    latitude: float
    longitude: float
    speed_kmh: Optional[float] = None
    heading: Optional[float] = None
    accuracy_meters: Optional[float] = None


class JourneyCreate(BaseModel):
    """Journey creation schema."""
    vehicle_id: int
    route_name: str
    start_latitude: Optional[float] = None
    start_longitude: Optional[float] = None


class JourneyUpdate(BaseModel):
    """Journey update schema."""
    end_latitude: Optional[float] = None
    end_longitude: Optional[float] = None
    status: Optional[str] = None
    distance_km: Optional[float] = None


class LocationResponse(BaseModel):
    """Location response schema."""
    id: int
    journey_id: int
    latitude: float
    longitude: float
    speed_kmh: Optional[float]
    heading: Optional[float]
    accuracy_meters: Optional[float]
    timestamp: datetime
    
    class Config:
        from_attributes = True


class JourneyResponse(BaseModel):
    """Journey response schema."""
    id: int
    vehicle_id: int
    driver_id: int
    route_name: str
    start_time: datetime
    end_time: Optional[datetime]
    status: str
    distance_km: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class NearbyDriverInfo(BaseModel):
    """Nearby driver information schema."""
    driver_id: int
    driver_name: str
    driver_phone: str
    vehicle_plate: str
    vehicle_make: str
    vehicle_model: str
    current_latitude: float
    current_longitude: float
    distance_km: float
    heading: Optional[float]
    speed_kmh: Optional[float]
    last_updated: datetime


class NearbyDriverResponse(BaseModel):
    """Response for nearby drivers query."""
    drivers: List[NearbyDriverInfo]
    total_count: int
