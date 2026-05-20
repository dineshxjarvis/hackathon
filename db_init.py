"""
SQLAlchemy Database Setup and Seeding for AgriFlow
Creates farmers and loans tables with authentic Kaggle crop recommendation metrics
"""
import pandas as pd
import os
import random
from database import init_db as create_tables, SessionLocal
from models import Farmer

def init_db():
    """Initialize database tables using SQLAlchemy"""
    create_tables()
    print("✓ Database tables created/verified successfully")

def load_sample_data():
    """Load sample farmer data, seeding parameters dynamically from authentic Kaggle crop recommendations"""
    db = SessionLocal()
    
    try:
        # Load the downloaded Kaggle dataset
        kaggle_csv_path = 'data/raw/Crop_recommendation.csv'
        if not os.path.exists(kaggle_csv_path):
            raise FileNotFoundError(f"Kaggle dataset not found at {kaggle_csv_path}")
            
        df_kaggle = pd.read_csv(kaggle_csv_path)
        print(f"✓ Found Kaggle dataset with {len(df_kaggle)} rows. Seeding profiles...")
        
        # Crop mapping for our farmers
        farmers_setup = [
            {"mobile": "9176543210", "name": "Raj Kumar", "district": "Madurai", "land_acres": 6.17, "crop_label": "rice"},
            {"mobile": "9287654321", "name": "Priya Singh", "district": "Chennai", "land_acres": 4.45, "crop_label": "maize"},
            {"mobile": "9398765432", "name": "Arjun Patel", "district": "Coimbatore", "land_acres": 7.86, "crop_label": "cotton"},
            {"mobile": "9409876543", "name": "Lakshmi Devi", "district": "Tiruchirappalli", "land_acres": 4.94, "crop_label": "coconut"},
            {"mobile": "9510987654", "name": "Vikram Sharma", "district": "Salem", "land_acres": 3.71, "crop_label": "coffee"}
        ]
        
        for farmer in farmers_setup:
            # Check if farmer already exists
            existing = db.query(Farmer).filter(Farmer.mobile == farmer["mobile"]).first()
            if existing:
                continue
                
            # Query all Kaggle records matching the farmer's crop
            crop_rows = df_kaggle[df_kaggle['label'] == farmer['crop_label']]
            if len(crop_rows) > 0:
                # Pick a random record for realistic variation
                sampled_row = crop_rows.sample(n=1).iloc[0]
                
                new_farmer = Farmer(
                    mobile=farmer["mobile"],
                    name=farmer["name"],
                    district=farmer["district"],
                    land_acres=farmer["land_acres"],
                    soil_ph=float(sampled_row["ph"]),
                    ndvi=0.65 + (random.random() * 0.25),
                    dcs_score=0.0,
                    nitrogen=float(sampled_row["N"]),
                    phosphorus=float(sampled_row["P"]),
                    potassium=float(sampled_row["K"]),
                    humidity=float(sampled_row["humidity"]),
                    rainfall=float(sampled_row["rainfall"]),
                    crop=farmer["crop_label"].capitalize(),
                    farmer_id=f"AGRI-{farmer['mobile'][-4:]}"
                )
            else:
                new_farmer = Farmer(
                    mobile=farmer["mobile"],
                    name=farmer["name"],
                    district=farmer["district"],
                    land_acres=farmer["land_acres"],
                    soil_ph=6.8,
                    ndvi=0.75,
                    dcs_score=0.0,
                    nitrogen=80.0,
                    phosphorus=40.0,
                    potassium=40.0,
                    humidity=80.0,
                    rainfall=1000.0,
                    crop=farmer["crop_label"].capitalize(),
                    farmer_id=f"AGRI-{farmer['mobile'][-4:]}"
                )
            db.add(new_farmer)
            
        db.commit()
        print(f"✓ Successfully seeded farmers with live Kaggle N-P-K data!")
        
    except Exception as e:
        print(f"⚠ Kaggle dataset loading failed: {e}")
        print("Falling back to default mock data...")
        
        mock_data = [
            {'mobile': '9176543210', 'name': 'Raj Kumar', 'district': 'Madurai', 'land_acres': 6.17, 'soil_ph': 6.8, 'ndvi': 0.78, 'nitrogen': 90.0, 'phosphorus': 42.0, 'potassium': 43.0, 'humidity': 82.0, 'rainfall': 202.9, 'crop': 'Rice'},
            {'mobile': '9287654321', 'name': 'Priya Singh', 'district': 'Chennai', 'land_acres': 4.45, 'soil_ph': 6.5, 'ndvi': 0.65, 'nitrogen': 85.0, 'phosphorus': 58.0, 'potassium': 41.0, 'humidity': 80.3, 'rainfall': 226.6, 'crop': 'Maize'},
        ]
        
        for mock in mock_data:
            existing = db.query(Farmer).filter(Farmer.mobile == mock["mobile"]).first()
            if not existing:
                new_farmer = Farmer(**mock)
                new_farmer.farmer_id = f"AGRI-{mock['mobile'][-4:]}"
                db.add(new_farmer)
        db.commit()
        print(f"✓ Loaded mock farmer records")
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Initializing and Seeding AgriFlow Database via SQLAlchemy...")
    init_db()
    load_sample_data()
    print("✓ Database ready")
    
    # Test query
    db = SessionLocal()
    farmer = db.query(Farmer).filter(Farmer.mobile == '9176543210').first()
    if farmer:
        print(f"\nTest query result for {farmer.name}:")
        print(f"• Crop: {farmer.crop}")
        print(f"• Nitrogen (N): {farmer.nitrogen} ppm | Phosphorus (P): {farmer.phosphorus} ppm | Potassium (K): {farmer.potassium} ppm")
        print(f"• Soil pH: {farmer.soil_ph} | Rain: {farmer.rainfall:.1f} mm | Humidity: {farmer.humidity:.1f}%")
    db.close()
