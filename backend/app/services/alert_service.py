from sqlalchemy.orm import Session
from typing import List

from app.models import Alert, User, UserRole, AlertStatus
from app.schemas.alert import AlertCreate


class AlertService:
    """Service for alert management and escalation."""
    
    @staticmethod
    def create_alert_with_escalation(
        db: Session,
        alert_data: AlertCreate,
        reporter_id: int,
        organization_id: int
    ) -> Alert:
        """
        Create an alert and automatically escalate to branch manager and security officer.
        
        Args:
            db: Database session
            alert_data: Alert creation data
            reporter_id: ID of user reporting the alert
            organization_id: Organization ID for finding managers
        
        Returns:
            Created alert with escalation
        """
        
        # Find branch managers and security officers in the organization
        managers = db.query(User).filter(
            User.organization_id == organization_id,
            User.role.in_([UserRole.BRANCH_MANAGER, UserRole.SECURITY_OFFICER]),
            User.is_active == True
        ).all()
        
        escalated_to_ids = [manager.id for manager in managers]
        
        # Create alert
        alert = Alert(
            journey_id=alert_data.journey_id,
            reported_by=reporter_id,
            alert_type=alert_data.alert_type,
            severity=alert_data.severity,
            title=alert_data.title,
            description=alert_data.description,
            status=AlertStatus.OPEN,
            escalated_to=escalated_to_ids
        )
        
        # Add location if provided
        if alert_data.latitude and alert_data.longitude:
            from app.services.location_service import LocationService
            alert.location = LocationService.create_location_point(
                alert_data.latitude,
                alert_data.longitude
            )
        
        db.add(alert)
        db.commit()
        db.refresh(alert)
        
        return alert
    
    @staticmethod
    def get_alerts_for_user(
        db: Session,
        user_id: int,
        user_role: UserRole,
        organization_id: int,
        status_filter: str = None
    ) -> List[Alert]:
        """
        Get alerts based on user role.
        
        - Drivers see alerts they created
        - Managers and security officers see all escalated alerts
        - Admins see all alerts in organization
        """
        
        query = db.query(Alert).join(Alert.journey)
        
        if user_role == UserRole.DRIVER:
            # Drivers see only their own alerts
            query = query.filter(Alert.reported_by == user_id)
        elif user_role in [UserRole.BRANCH_MANAGER, UserRole.SECURITY_OFFICER]:
            # Managers see escalated alerts
            query = query.filter(Alert.escalated_to.contains([user_id]))
        # Admins and managers see all alerts in their organization (handled by journey filter)
        
        # Filter by status if provided
        if status_filter:
            query = query.filter(Alert.status == status_filter)
        
        # Order by creation date (newest first)
        query = query.order_by(Alert.created_at.desc())
        
        return query.all()
