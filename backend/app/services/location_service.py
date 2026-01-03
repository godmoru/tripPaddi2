from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_MakePoint
from geoalchemy2.elements import WKTElement

from app.models import Journey, Location, Driver, User, Vehicle, JourneyStatus
from app.schemas.journey import NearbyDriverInfo


class LocationService:
    """Service for location-based operations."""
    
    @staticmethod
    def find_nearby_drivers(
        db: Session,
        current_latitude: float,
        current_longitude: float,
        organization_id: int,
        max_distance_km: float = 100.0,
        exclude_driver_id: int = None
    ) -> List[NearbyDriverInfo]:
        """
        Find drivers within specified distance using PostGIS.
        
        Args:
            db: Database session
            current_latitude: Current latitude
            current_longitude: Current longitude
            organization_id: Organization ID for multi-tenant filtering
            max_distance_km: Maximum distance in kilometers (default 100km)
            exclude_driver_id: Driver ID to exclude from results (usually current driver)
        
        Returns:
            List of nearby driver information
        """
        
        # Create point for current location (SRID 4326 = WGS84)
        current_point = WKTElement(f'POINT({current_longitude} {current_latitude})', srid=4326)
        
        # Query for active journeys with recent locations
        # Join with driver, user, and vehicle to get all necessary info
        query = db.query(
            Driver.id.label('driver_id'),
            User.full_name.label('driver_name'),
            User.phone_number.label('driver_phone'),
            Vehicle.plate_number.label('vehicle_plate'),
            Vehicle.make.label('vehicle_make'),
            Vehicle.model.label('vehicle_model'),
            Location.latitude,
            Location.longitude,
            Location.speed_kmh,
            Location.heading,
            Location.timestamp,
            # Calculate distance in meters, convert to km
            (ST_Distance(Location.geog, current_point) / 1000).label('distance_km')
        ).join(
            Journey, Journey.id == Location.journey_id
        ).join(
            Driver, Driver.id == Journey.driver_id
        ).join(
            User, User.id == Driver.user_id
        ).join(
            Vehicle, Vehicle.id == Journey.vehicle_id
        ).filter(
            and_(
                Journey.status == JourneyStatus.IN_PROGRESS,
                User.organization_id == organization_id,
                # Use PostGIS ST_DWithin for efficient spatial filtering
                # Distance is in meters for geography type
                ST_DWithin(Location.geog, current_point, max_distance_km * 1000)
            )
        )
        
        # Exclude current driver if specified
        if exclude_driver_id:
            query = query.filter(Driver.id != exclude_driver_id)
        
        # Get only the most recent location for each journey
        # Subquery to get latest location per journey
        latest_locations = db.query(
            Location.journey_id,
            func.max(Location.timestamp).label('max_timestamp')
        ).group_by(Location.journey_id).subquery()
        
        query = query.join(
            latest_locations,
            and_(
                Location.journey_id == latest_locations.c.journey_id,
                Location.timestamp == latest_locations.c.max_timestamp
            )
        )
        
        # Order by distance
        query = query.order_by('distance_km')
        
        # Execute query
        results = query.all()
        
        # Convert to response schema
        nearby_drivers = [
            NearbyDriverInfo(
                driver_id=row.driver_id,
                driver_name=row.driver_name,
                driver_phone=row.driver_phone,
                vehicle_plate=row.vehicle_plate,
                vehicle_make=row.vehicle_make,
                vehicle_model=row.vehicle_model,
                current_latitude=row.latitude,
                current_longitude=row.longitude,
                distance_km=round(row.distance_km, 2),
                heading=row.heading,
                speed_kmh=row.speed_kmh,
                last_updated=row.timestamp
            )
            for row in results
        ]
        
        return nearby_drivers
    
    @staticmethod
    def create_location_point(latitude: float, longitude: float) -> WKTElement:
        """Create a PostGIS point from latitude and longitude."""
        return WKTElement(f'POINT({longitude} {latitude})', srid=4326)
