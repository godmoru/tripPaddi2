from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core import get_db, get_current_user_id
from app.models import Journey, Location, Driver, User, Vehicle, JourneyStatus
from app.schemas.journey import (
    JourneyCreate,
    JourneyUpdate,
    JourneyResponse,
    LocationUpdate,
    NearbyDriverResponse,
)
from app.services.location_service import LocationService

router = APIRouter(prefix="/api/journeys", tags=["Journeys"])


@router.post("/start", response_model=JourneyResponse, status_code=status.HTTP_201_CREATED)
async def start_journey(
    journey_data: JourneyCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Start a new journey (Driver only)."""
    
    # Get driver profile
    driver = db.query(Driver).join(User).filter(
        User.id == user_id,
        Driver.user_id == user_id
    ).first()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only drivers can start journeys"
        )
    
    # Verify vehicle belongs to same organization
    vehicle = db.query(Vehicle).join(User).filter(
        Vehicle.id == journey_data.vehicle_id,
        User.organization_id == User.organization_id
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Create journey
    journey = Journey(
        vehicle_id=journey_data.vehicle_id,
        driver_id=driver.id,
        route_name=journey_data.route_name,
        status=JourneyStatus.IN_PROGRESS
    )
    
    # Add start location if provided
    if journey_data.start_latitude and journey_data.start_longitude:
        journey.start_location = LocationService.create_location_point(
            journey_data.start_latitude,
            journey_data.start_longitude
        )
    
    db.add(journey)
    db.commit()
    db.refresh(journey)
    
    return journey


@router.put("/{journey_id}/location", status_code=status.HTTP_200_OK)
async def update_location(
    journey_id: int,
    location_data: LocationUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update current location for an active journey."""
    
    # Verify journey belongs to current driver
    journey = db.query(Journey).join(Driver).join(User).filter(
        Journey.id == journey_id,
        User.id == user_id,
        Journey.status == JourneyStatus.IN_PROGRESS
    ).first()
    
    if not journey:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active journey not found"
        )
    
    # Create location record
    location = Location(
        journey_id=journey_id,
        latitude=location_data.latitude,
        longitude=location_data.longitude,
        geog=LocationService.create_location_point(
            location_data.latitude,
            location_data.longitude
        ),
        speed_kmh=location_data.speed_kmh,
        heading=location_data.heading,
        accuracy_meters=location_data.accuracy_meters
    )
    
    db.add(location)
    db.commit()
    
    return {"message": "Location updated successfully"}


@router.get("/nearby", response_model=NearbyDriverResponse)
async def get_nearby_drivers(
    latitude: float,
    longitude: float,
    max_distance: float = 100.0,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get nearby drivers within specified distance (default 100km)."""
    
    # Get current user's organization and driver profile
    user = db.query(User).filter(User.id == user_id).first()
    driver = db.query(Driver).filter(Driver.user_id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Find nearby drivers
    nearby_drivers = LocationService.find_nearby_drivers(
        db=db,
        current_latitude=latitude,
        current_longitude=longitude,
        organization_id=user.organization_id,
        max_distance_km=max_distance,
        exclude_driver_id=driver.id if driver else None
    )
    
    return NearbyDriverResponse(
        drivers=nearby_drivers,
        total_count=len(nearby_drivers)
    )


@router.post("/{journey_id}/end", response_model=JourneyResponse)
async def end_journey(
    journey_id: int,
    journey_update: JourneyUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """End an active journey."""
    
    # Verify journey belongs to current driver
    journey = db.query(Journey).join(Driver).join(User).filter(
        Journey.id == journey_id,
        User.id == user_id,
        Journey.status == JourneyStatus.IN_PROGRESS
    ).first()
    
    if not journey:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active journey not found"
        )
    
    # Update journey
    from datetime import datetime
    journey.end_time = datetime.utcnow()
    journey.status = JourneyStatus.COMPLETED
    
    if journey_update.end_latitude and journey_update.end_longitude:
        journey.end_location = LocationService.create_location_point(
            journey_update.end_latitude,
            journey_update.end_longitude
        )
    
    if journey_update.distance_km:
        journey.distance_km = journey_update.distance_km
    
    db.commit()
    db.refresh(journey)
    
    return journey


@router.get("/active", response_model=List[JourneyResponse])
async def get_active_journeys(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get active journeys (filtered by role)."""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Query active journeys in the same organization
    query = db.query(Journey).join(Driver).join(User).join(Vehicle).filter(
        User.organization_id == user.organization_id,
        Journey.status == JourneyStatus.IN_PROGRESS
    )
    
    # Drivers see only their own journeys
    from app.models import UserRole
    if user.role == UserRole.DRIVER:
        driver = db.query(Driver).filter(Driver.user_id == user_id).first()
        if driver:
            query = query.filter(Journey.driver_id == driver.id)
    
    journeys = query.all()
    return journeys
