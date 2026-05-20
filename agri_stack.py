"""
Farmer data aggregation from SQLite using SQLAlchemy
Integrates: PM-KISAN, Soil Health, Land Records, e-NAM
"""
import logging
from typing import Dict, Optional
from database import SessionLocal
from models import Farmer, Loan

logger = logging.getLogger(__name__)

def get_farmer_data(mobile: str) -> Optional[Dict]:
    """
    Fetch farmer data from SQLite database using fuzzy mobile match
    """
    try:
        db = SessionLocal()
        last_4 = mobile[-4:]
        farmer = db.query(Farmer).filter(Farmer.mobile.like(f'%{last_4}%')).first()
        db.close()
        
        if not farmer:
            logger.warning(f"Farmer not found for mobile: {mobile}")
            return None
            
        return {
            "name": farmer.name,
            "mobile": farmer.mobile,
            "land_acres": farmer.land_acres,
            "district": farmer.district,
            "soil_ph": farmer.soil_ph,
            "ndvi": farmer.ndvi,
            "dcs_score": farmer.dcs_score,
            "nitrogen": farmer.nitrogen,
            "phosphorus": farmer.phosphorus,
            "potassium": farmer.potassium,
            "humidity": farmer.humidity,
            "rainfall": farmer.rainfall,
            "crop": farmer.crop,
            "farmer_id": farmer.farmer_id,
            "is_tenant_farmer": farmer.is_tenant_farmer
        }
    except Exception as e:
        logger.error(f"Error fetching farmer data: {e}")
        return None

def get_farmer_by_mobile_exact(mobile: str) -> Optional[Dict]:
    """
    Fetch farmer data from SQLite database using exact mobile match
    """
    try:
        db = SessionLocal()
        farmer = db.query(Farmer).filter(Farmer.mobile == mobile).first()
        db.close()
        
        if not farmer:
            return None
            
        return {
            "name": farmer.name,
            "mobile": farmer.mobile,
            "land_acres": farmer.land_acres,
            "district": farmer.district,
            "soil_ph": farmer.soil_ph,
            "ndvi": farmer.ndvi,
            "dcs_score": farmer.dcs_score,
            "nitrogen": farmer.nitrogen,
            "phosphorus": farmer.phosphorus,
            "potassium": farmer.potassium,
            "humidity": farmer.humidity,
            "rainfall": farmer.rainfall,
            "crop": farmer.crop,
            "farmer_id": farmer.farmer_id,
            "is_tenant_farmer": farmer.is_tenant_farmer
        }
    except Exception as e:
        logger.error(f"Error fetching exact farmer data: {e}")
        return None

def get_farmer_loans(mobile: str) -> list:
    """Get loan history for farmer"""
    try:
        db = SessionLocal()
        last_4 = mobile[-4:]
        loans = db.query(Loan).filter(Loan.farmer_mobile.like(f'%{last_4}%')).order_by(Loan.created_at.desc()).all()
        result = [
            {
                "id": loan.id,
                "farmer_mobile": loan.farmer_mobile,
                "amount": loan.amount,
                "purpose": loan.purpose,
                "status": loan.status,
                "created_at": loan.created_at,
                "cooling_off_expires_at": loan.cooling_off_expires_at,
                "is_cancelled": loan.is_cancelled,
                "shap_explanations": loan.shap_explanations,
                "kfs_pdf_path": loan.kfs_pdf_path
            }
            for loan in loans
        ]
        db.close()
        return result
    except Exception as e:
        logger.error(f"Error fetching loans: {e}")
        return []

def add_loan(mobile: str, amount: float, purpose: str, cooling_off_expires_at=None, shap_explanations=None, kfs_pdf_path=None) -> bool:
    """Add new loan record"""
    try:
        db = SessionLocal()
        new_loan = Loan(
            farmer_mobile=mobile,
            amount=amount,
            purpose=purpose,
            status='ACTIVE',
            cooling_off_expires_at=cooling_off_expires_at,
            shap_explanations=shap_explanations,
            kfs_pdf_path=kfs_pdf_path
        )
        db.add(new_loan)
        db.commit()
        db.close()
        logger.info(f"Loan added for {mobile}: ₹{amount}")
        return True
    except Exception as e:
        logger.error(f"Error adding loan: {e}")
        return False

def add_farmer(farmer_dict: dict) -> bool:
    """Add a new farmer record to the SQLite database"""
    try:
        db = SessionLocal()
        new_farmer = Farmer(
            mobile=farmer_dict.get("mobile"),
            name=farmer_dict.get("name"),
            district=farmer_dict.get("district"),
            land_acres=farmer_dict.get("land_acres", 2.5),
            soil_ph=farmer_dict.get("soil_ph", 6.5),
            ndvi=farmer_dict.get("ndvi", 0.75),
            dcs_score=farmer_dict.get("dcs_score", 0.0),
            nitrogen=farmer_dict.get("nitrogen", 80.0),
            phosphorus=farmer_dict.get("phosphorus", 40.0),
            potassium=farmer_dict.get("potassium", 40.0),
            humidity=farmer_dict.get("humidity", 80.0),
            rainfall=farmer_dict.get("rainfall", 1000.0),
            crop=farmer_dict.get("crop", "Rice"),
            farmer_id=farmer_dict.get("farmer_id"),
            is_tenant_farmer=farmer_dict.get("is_tenant_farmer", False)
        )
        db.add(new_farmer)
        db.commit()
        db.close()
        logger.info(f"Farmer added successfully: {farmer_dict.get('name')} ({farmer_dict.get('mobile')})")
        return True
    except Exception as e:
        logger.error(f"Error adding farmer: {e}")
        return False

def update_farmer_dcs(mobile: str, dcs_score: float) -> bool:
    """Update DCS score for farmer"""
    try:
        db = SessionLocal()
        last_4 = mobile[-4:]
        farmer = db.query(Farmer).filter(Farmer.mobile.like(f'%{last_4}%')).first()
        if farmer:
            farmer.dcs_score = dcs_score
            db.commit()
        db.close()
        return True
    except Exception as e:
        logger.error(f"Error updating DCS: {e}")
        return False

def get_all_farmers() -> list:
    """Fetch all farmer records from the database"""
    try:
        db = SessionLocal()
        farmers = db.query(Farmer).all()
        result = [
            {
                "id": farmer.id,
                "name": farmer.name,
                "mobile": farmer.mobile,
                "district": farmer.district,
                "land_acres": farmer.land_acres,
                "crop": farmer.crop,
                "dcs_score": farmer.dcs_score
            }
            for farmer in farmers
        ]
        db.close()
        return result
    except Exception as e:
        logger.error(f"Error fetching all farmers: {e}")
        return []

def get_all_loans() -> list:
    """Fetch all loan records from the database"""
    try:
        db = SessionLocal()
        loans = db.query(Loan).order_by(Loan.created_at.desc()).all()
        result = [
            {
                "id": loan.id,
                "farmer_mobile": loan.farmer_mobile,
                "amount": loan.amount,
                "purpose": loan.purpose,
                "status": loan.status,
                "created_at": loan.created_at,
                "kfs_pdf_path": loan.kfs_pdf_path
            }
            for loan in loans
        ]
        db.close()
        return result
    except Exception as e:
        logger.error(f"Error fetching all loans: {e}")
        return []

def delete_farmer(mobile: str) -> bool:
    """Delete a farmer record from SQLite database using exact mobile matching"""
    try:
        db = SessionLocal()
        farmer = db.query(Farmer).filter(Farmer.mobile == mobile).first()
        if farmer:
            db.delete(farmer)
            db.commit()
            logger.info(f"Farmer deleted successfully: {mobile}")
        db.close()
        return True
    except Exception as e:
        logger.error(f"Error deleting farmer: {e}")
        return False

def update_farmer_fields(mobile: str, fields_dict: dict) -> bool:
    """Update arbitrary fields of a farmer record in SQLite database"""
    try:
        db = SessionLocal()
        farmer = db.query(Farmer).filter(Farmer.mobile == mobile).first()
        if farmer:
            for key, value in fields_dict.items():
                if hasattr(farmer, key):
                    setattr(farmer, key, value)
            db.commit()
            logger.info(f"Farmer fields updated successfully for mobile: {mobile}")
        db.close()
        return True
    except Exception as e:
        logger.error(f"Error updating farmer fields: {e}")
        return False
