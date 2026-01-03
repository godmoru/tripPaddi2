from sqlalchemy import Column, Integer, ForeignKey, DateTime, Float, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
from app.core.database import Base


class Location(Base):
    """Real-time location tracking model."""
    
    __tablename__ = "locations"
    
    id = Column(Integer, primary_key=True, index=True)
    journey_id = Column(Integer, ForeignKey("journeys.id", ondelete="CASCADE"), nullable=False, index=True)
    
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    # PostGIS geography point for efficient spatial queries
    geog = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    
    speed_kmh = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)  # Compass direction in degrees
    accuracy_meters = Column(Float, nullable=True)
    
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    journey = relationship("Journey", back_populates="locations")
    
    def __repr__(self):
        return f"<Location(id={self.id}, lat={self.latitude}, lon={self.longitude})>"


# Create spatial index for efficient geospatial queries
Index('idx_locations_geog', Location.geog, postgresql_using='gist')
Index('idx_locations_journey_timestamp', Location.journey_id, Location.timestamp)
