# Import all models for Alembic migrations
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.models.driver import Driver
from app.models.vehicle import Vehicle, VehicleStatus
from app.models.journey import Journey, JourneyStatus
from app.models.location import Location
from app.models.alert import Alert, AlertType, AlertSeverity, AlertStatus
from app.models.message import Message

__all__ = [
    "Organization",
    "User",
    "UserRole",
    "Driver",
    "Vehicle",
    "VehicleStatus",
    "Journey",
    "JourneyStatus",
    "Location",
    "Alert",
    "AlertType",
    "AlertSeverity",
    "AlertStatus",
    "Message",
]
