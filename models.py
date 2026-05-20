from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Farmer(Base):
    """Farmer profile model"""
    __tablename__ = "farmers"
    
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(String, unique=True, index=True, nullable=True) # New field
    mobile = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    district = Column(String)
    land_acres = Column(Float, default=2.5)
    soil_ph = Column(Float, default=6.5)
    ndvi = Column(Float, default=0.75)
    dcs_score = Column(Float, default=0.0)
    nitrogen = Column(Float, default=80.0)
    phosphorus = Column(Float, default=40.0)
    potassium = Column(Float, default=40.0)
    humidity = Column(Float, default=80.0)
    rainfall = Column(Float, default=1000.0)
    crop = Column(String, default="Rice")
    
    is_tenant_farmer = Column(Boolean, default=False) # New field
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    loans = relationship("Loan", back_populates="farmer", cascade="all, delete-orphan")


class Loan(Base):
    """Loan/Transaction model"""
    __tablename__ = "loans"
    
    id = Column(Integer, primary_key=True, index=True)
    farmer_mobile = Column(String, ForeignKey("farmers.mobile"), index=True)
    amount = Column(Float)  # In INR
    purpose = Column(String)
    status = Column(String)  # PENDING, ACTIVE, SUCCESS, FAILED, CANCELLED
    
    # New compliance fields
    cooling_off_expires_at = Column(DateTime, nullable=True)
    is_cancelled = Column(Boolean, default=False)
    shap_explanations = Column(JSON, nullable=True)
    kfs_pdf_path = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    farmer = relationship("Farmer", back_populates="loans")

class WhatsAppLog(Base):
    """WhatsApp interaction log"""
    __tablename__ = "whatsapp_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, index=True)
    message_in = Column(String)
    message_out = Column(String)
    interaction_type = Column(String)  # QUERY, ASSESSMENT, PAYMENT
    created_at = Column(DateTime, default=datetime.utcnow)


class DcsAuditTrail(Base):
    """Auditing ledger for Digital Credit Score subcomponents"""
    __tablename__ = "dcs_audit_trails"
    
    id = Column(Integer, primary_key=True, index=True)
    farmer_mobile = Column(String, index=True)
    dcs_score = Column(Float)
    
    # Subcomponents
    ndvi_score = Column(Float)
    land_score = Column(Float)
    soil_score = Column(Float)
    weather_score = Column(Float)
    
    # Raw values for context
    nitrogen = Column(Float)
    phosphorus = Column(Float)
    potassium = Column(Float)
    soil_ph = Column(Float)
    rainfall = Column(Float)
    ndvi_value = Column(Float)
    
    # Weather anomaly tracking
    weather_anomaly_detected = Column(Boolean, default=False)
    weather_anomaly_reason = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
