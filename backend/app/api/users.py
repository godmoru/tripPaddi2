from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from app.core import get_db, get_current_user_id, get_password_hash
from app.models import User, Driver, UserRole
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    DriverProfileCreate,
    DriverProfileUpdate,
    DriverProfileResponse,
)

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get current user details."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create new user (Admin/Manager only)."""
    
    current_user = db.query(User).filter(User.id == user_id).first()
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Check if email exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        phone_number=user_data.phone_number,
        role=user_data.role,
        organization_id=current_user.organization_id,
        is_active=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@router.get("/", response_model=List[UserResponse])
async def list_users(
    role_filter: str = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """List all users in organization."""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    query = db.query(User).filter(
        User.organization_id == user.organization_id
    )
    
    if role_filter:
        query = query.filter(User.role == role_filter)
    
    users = query.order_by(User.created_at.desc()).all()
    return users


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    target_user_id: int,
    user_data: UserUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update user (Admin/Manager only)."""
    
    current_user = db.query(User).filter(User.id == user_id).first()
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    target_user = db.query(User).filter(
        User.id == target_user_id,
        User.organization_id == current_user.organization_id
    ).first()
    
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    if user_data.email:
        target_user.email = user_data.email
    if user_data.full_name:
        target_user.full_name = user_data.full_name
    if user_data.phone_number:
        target_user.phone_number = user_data.phone_number
    if user_data.role:
        target_user.role = user_data.role
    if user_data.is_active is not None:
        target_user.is_active = user_data.is_active
    if user_data.mfa_enabled is not None:
        target_user.mfa_enabled = user_data.mfa_enabled
    
    db.commit()
    db.refresh(target_user)
    
    return target_user


@router.post("/drivers", response_model=DriverProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_driver_profile(
    driver_data: DriverProfileCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create driver profile for a user (Admin/Manager only)."""
    
    current_user = db.query(User).filter(User.id == user_id).first()
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Check if user exists and is in same organization
    target_user = db.query(User).filter(
        User.id == driver_data.user_id,
        User.organization_id == current_user.organization_id
    ).first()
    
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if driver profile already exists
    existing = db.query(Driver).filter(Driver.user_id == driver_data.user_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Driver profile already exists for this user"
        )
    
    driver = Driver(
        user_id=driver_data.user_id,
        license_number=driver_data.license_number,
        license_expiry=driver_data.license_expiry,
        branch_id=driver_data.branch_id,
        emergency_contact=driver_data.emergency_contact,
        is_available=True
    )
    
    db.add(driver)
    db.commit()
    db.refresh(driver)
    
    return driver


@router.get("/drivers", response_model=List[DriverProfileResponse])
async def list_drivers(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """List all drivers in organization."""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    drivers = db.query(Driver).join(User).filter(
        User.organization_id == user.organization_id
    ).all()
    
    return drivers
