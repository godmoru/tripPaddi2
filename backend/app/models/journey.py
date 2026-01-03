from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
from enum import Enum
from app.core.database import Base


class JourneyStatus(str, Enum):
    """Journey status enumeration."""
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class Journey(Base):
    """Journey/Trip model for tracking vehicle trips."""
    
    __tablename__ = "journeys"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="CASCADE"), nullable=False, index=True)
    
    route_name = Column(String(255), nullable=False)
    start_location = Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    end_location = Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    
    start_time = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)
    
    status = Column(SQLEnum(JourneyStatus), nullable=False, default=JourneyStatus.IN_PROGRESS)
    distance_km = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="journeys")
    driver = relationship("Driver", back_populates="journeys")
    locations = relationship("Location", back_populates="journey", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="journey", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Journey(id={self.id}, route='{self.route_name}', status='{self.status}')>"
