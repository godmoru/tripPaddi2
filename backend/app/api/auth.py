from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta

from app.core import (
    get_db,
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.models import Organization, User, UserRole
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    RegisterOrganizationRequest,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_organization(
    request: RegisterOrganizationRequest,
    db: Session = Depends(get_db)
):
    """Register a new organization with an admin user."""
    
    # Check if organization already exists
    existing_org = db.query(Organization).filter(
        Organization.name == request.organization_name
    ).first()
    if existing_org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organization name already exists"
        )
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == request.admin_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create organization
    organization = Organization(
        name=request.organization_name,
        is_active=True
    )
    db.add(organization)
    db.flush()
    
    # Create admin user
    admin_user = User(
        email=request.admin_email,
        hashed_password=get_password_hash(request.admin_password),
        full_name=request.admin_full_name,
        phone_number=request.admin_phone_number,
        role=UserRole.ADMIN,
        organization_id=organization.id,
        is_active=True
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    # Generate tokens
    access_token = create_access_token(
        data={"sub": admin_user.id, "org_id": organization.id, "role": admin_user.role.value}
    )
    refresh_token = create_refresh_token(
        data={"sub": admin_user.id, "org_id": organization.id}
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login and get JWT tokens."""
    
    # Find user by email
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated"
        )
    
    # Generate tokens
    access_token = create_access_token(
        data={"sub": user.id, "org_id": user.organization_id, "role": user.role.value}
    )
    refresh_token = create_refresh_token(
        data={"sub": user.id, "org_id": user.organization_id}
    )
    
    # Update last login
    from datetime import datetime
    user.last_login = datetime.utcnow()
    db.commit()
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Refresh access token using refresh token."""
    
    payload = decode_token(request.refresh_token)
    
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user"
        )
    
    # Generate new tokens
    access_token = create_access_token(
        data={"sub": user.id, "org_id": user.organization_id, "role": user.role.value}
    )
    new_refresh_token = create_refresh_token(
        data={"sub": user.id, "org_id": user.organization_id}
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token
    )
