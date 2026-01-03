from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core import get_db, get_current_user_id
from app.models import User, Vehicle, VehicleStatus, UserRole
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse,
    VehicleAssignmentRequest,
)

router = APIRouter(prefix="/api/vehicles", tags=["Vehicles"])


@router.post("/", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    vehicle_data: VehicleCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new vehicle (Admin/Manager only)."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Check if plate number already exists
    existing = db.query(Vehicle).filter(
        Vehicle.plate_number == vehicle_data.plate_number
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle with this plate number already exists"
        )
    
    vehicle = Vehicle(
        plate_number=vehicle_data.plate_number,
        make=vehicle_data.make,
        model=vehicle_data.model,
        year=vehicle_data.year,
        vin=vehicle_data.vin,
        organization_id=user.organization_id,
        status=VehicleStatus.ACTIVE
    )
    
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    
    return vehicle


@router.get("/", response_model=List[VehicleResponse])
async def list_vehicles(
    status_filter: str = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """List all vehicles in the organization."""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    query = db.query(Vehicle).filter(
        Vehicle.organization_id == user.organization_id
    )
    
    if status_filter:
        query = query.filter(Vehicle.status == status_filter)
    
    vehicles = query.order_by(Vehicle.created_at.desc()).all()
    return vehicles


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get vehicle details."""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id,
        Vehicle.organization_id == user.organization_id
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    return vehicle


@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: int,
    vehicle_data: VehicleUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update vehicle (Admin/Manager only)."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id,
        Vehicle.organization_id == user.organization_id
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Update fields
    if vehicle_data.plate_number:
        vehicle.plate_number = vehicle_data.plate_number
    if vehicle_data.make:
        vehicle.make = vehicle_data.make
    if vehicle_data.model:
        vehicle.model = vehicle_data.model
    if vehicle_data.year:
        vehicle.year = vehicle_data.year
    if vehicle_data.vin:
        vehicle.vin = vehicle_data.vin
    if vehicle_data.status:
        vehicle.status = vehicle_data.status
    
    db.commit()
    db.refresh(vehicle)
    
    return vehicle


@router.post("/{vehicle_id}/assign", response_model=VehicleResponse)
async def assign_vehicle(
    vehicle_id: int,
    assignment: VehicleAssignmentRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Assign vehicle to driver (Admin/Manager only)."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id,
        Vehicle.organization_id == user.organization_id
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    vehicle.assigned_driver_id = assignment.driver_id
    db.commit()
    db.refresh(vehicle)
    
    return vehicle


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vehicle(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete vehicle (Admin only)."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id,
        Vehicle.organization_id == user.organization_id
    ).first()
    
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    db.delete(vehicle)
    db.commit()
    
    return None
