from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum, Text, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
from enum import Enum
from app.core.database import Base


class AlertType(str, Enum):
    """Alert type enumeration."""
    SECURITY = "SECURITY"
    VEHICLE_ISSUE = "VEHICLE_ISSUE"
    EMERGENCY = "EMERGENCY"
    INFO = "INFO"


class AlertSeverity(str, Enum):
    """Alert severity enumeration."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AlertStatus(str, Enum):
    """Alert status enumeration."""
    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"


class Alert(Base):
    """Alert/Incident model for driver reporting."""
    
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    journey_id = Column(Integer, ForeignKey("journeys.id", ondelete="CASCADE"), nullable=False, index=True)
    reported_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    alert_type = Column(SQLEnum(AlertType), nullable=False)
    severity = Column(SQLEnum(AlertSeverity), nullable=False, default=AlertSeverity.MEDIUM)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    location = Column(Geography(geometry_type='POINT', srid=4326), nullable=True)
    
    status = Column(SQLEnum(AlertStatus), nullable=False, default=AlertStatus.OPEN)
    escalated_to = Column(ARRAY(Integer), default=[])  # Array of user IDs
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    journey = relationship("Journey", back_populates="alerts")
    reporter = relationship("User", back_populates="reported_alerts", foreign_keys=[reported_by])
    
    def __repr__(self):
        return f"<Alert(id={self.id}, type='{self.alert_type}', severity='{self.severity}')>"
