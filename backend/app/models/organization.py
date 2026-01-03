from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Organization(Base):
    """Organization/Company model for multi-tenant architecture."""
    
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    reg_number = Column(String(255), nullable=False, unique=True, index=True)
    contact_person_name = Column(String(255), nullable=True)
    emergency_contact = Column(String(255), nullable=True, unique=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    subscription_tier = Column(String(50), default="basic")  # basic, premium, enterprise
    is_active = Column(Boolean, default=True, nullable=False)
    settings = Column(JSON, default={})  # Organization-specific settings
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    vehicles = relationship("Vehicle", back_populates="organization", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name='{self.name}')>"
