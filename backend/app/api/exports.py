from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import io
import csv

from app.core import get_db, get_current_user_id
from app.models import User, Journey, Alert, Vehicle, Driver, UserRole

router = APIRouter(prefix="/api/exports", tags=["Exports"])


@router.get("/journeys")
async def export_journeys(
    format: str = "csv",  # csv, excel, pdf
    start_date: str = None,
    end_date: str = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Export journeys data."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER, UserRole.BRANCH_MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Build query
    query = db.query(Journey).join(Driver).join(User).join(Vehicle).filter(
        User.organization_id == user.organization_id
    )
    
    # Apply date filters
    if start_date:
        query = query.filter(Journey.start_time >= start_date)
    if end_date:
        query = query.filter(Journey.start_time <= end_date)
    
    journeys = query.all()
    
    # Generate CSV
    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "Journey ID", "Vehicle Plate", "Driver Name", "Route", 
            "Start Time", "End Time", "Status", "Distance (km)"
        ])
        
        # Data
        for journey in journeys:
            writer.writerow([
                journey.id,
                journey.vehicle.plate_number,
                journey.driver.user.full_name,
                journey.route_name,
                journey.start_time.isoformat() if journey.start_time else "",
                journey.end_time.isoformat() if journey.end_time else "",
                journey.status.value,
                journey.distance_km or ""
            ])
        
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=journeys_{datetime.now().strftime('%Y%m%d')}.csv"
            }
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only CSV format is currently supported"
    )


@router.get("/alerts")
async def export_alerts(
    format: str = "csv",
    start_date: str = None,
    end_date: str = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Export alerts data."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER, UserRole.BRANCH_MANAGER, UserRole.SECURITY_OFFICER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Build query
    query = db.query(Alert).join(Journey).join(Driver).join(User).filter(
        User.organization_id == user.organization_id
    )
    
    # Apply date filters
    if start_date:
        query = query.filter(Alert.created_at >= start_date)
    if end_date:
        query = query.filter(Alert.created_at <= end_date)
    
    alerts = query.all()
    
    # Generate CSV
    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "Alert ID", "Type", "Severity", "Title", "Status",
            "Reported By", "Created At", "Resolved At"
        ])
        
        # Data
        for alert in alerts:
            reporter = db.query(User).filter(User.id == alert.reported_by).first()
            writer.writerow([
                alert.id,
                alert.alert_type.value,
                alert.severity.value,
                alert.title,
                alert.status.value,
                reporter.full_name if reporter else "",
                alert.created_at.isoformat(),
                alert.resolved_at.isoformat() if alert.resolved_at else ""
            ])
        
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=alerts_{datetime.now().strftime('%Y%m%d')}.csv"
            }
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only CSV format is currently supported"
    )


@router.get("/vehicles")
async def export_vehicles(
    format: str = "csv",
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Export vehicles data."""
    
    user = db.query(User).filter(User.id == user_id).first()
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    vehicles = db.query(Vehicle).filter(
        Vehicle.organization_id == user.organization_id
    ).all()
    
    # Generate CSV
    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "Vehicle ID", "Plate Number", "Make", "Model", "Year",
            "VIN", "Status", "Assigned Driver"
        ])
        
        # Data
        for vehicle in vehicles:
            driver_name = ""
            if vehicle.assigned_driver_id:
                driver = db.query(Driver).filter(Driver.id == vehicle.assigned_driver_id).first()
                if driver:
                    driver_name = driver.user.full_name
            
            writer.writerow([
                vehicle.id,
                vehicle.plate_number,
                vehicle.make,
                vehicle.model,
                vehicle.year,
                vehicle.vin or "",
                vehicle.status.value,
                driver_name
            ])
        
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=vehicles_{datetime.now().strftime('%Y%m%d')}.csv"
            }
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only CSV format is currently supported"
    )
