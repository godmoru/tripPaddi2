# Import all schemas
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    RegisterOrganizationRequest,
    UserResponse as AuthUserResponse,
)
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    DriverProfileCreate,
    DriverProfileUpdate,
    DriverProfileResponse,
)
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleAssignmentRequest,
    VehicleResponse,
)
from app.schemas.journey import (
    JourneyCreate,
    JourneyUpdate,
    JourneyResponse,
    LocationUpdate,
    LocationResponse,
    NearbyDriverInfo,
    NearbyDriverResponse,
)
from app.schemas.alert import (
    AlertCreate,
    AlertUpdate,
    AlertResponse,
)
from app.schemas.message import (
    MessageCreate,
    MessageResponse,
)

__all__ = [
    "LoginRequest",
    "TokenResponse",
    "RefreshTokenRequest",
    "RegisterOrganizationRequest",
    "AuthUserResponse",
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationResponse",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "DriverProfileCreate",
    "DriverProfileUpdate",
    "DriverProfileResponse",
    "VehicleCreate",
    "VehicleUpdate",
    "VehicleAssignmentRequest",
    "VehicleResponse",
    "JourneyCreate",
    "JourneyUpdate",
    "JourneyResponse",
    "LocationUpdate",
    "LocationResponse",
    "NearbyDriverInfo",
    "NearbyDriverResponse",
    "AlertCreate",
    "AlertUpdate",
    "AlertResponse",
    "MessageCreate",
    "MessageResponse",
]
