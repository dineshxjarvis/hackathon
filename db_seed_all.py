"""
AgriFlow Full Database Seeding
Ingests all 2,200 rows of the Kaggle Crop Recommendation dataset.
Generates realistic Tamil/Indian farmer names, mobiles, districts, and NDVI scores for all records.
"""
import sqlite3
import pandas as pd
import random
import os

DB_PATH = 'data/agriflow.db'

# Lists for realistic Tamil Nadu farmer profile generation
FIRST_NAMES = [
    'Anbarasan', 'Balaji', 'Chandran', 'Dinesh', 'Elango', 'Ganesan', 'Hari', 'Ilango', 'Jagan', 
    'Kumar', 'Loganathan', 'Mani', 'Nallathambi', 'Palani', 'Ranganathan', 'Saravanan', 'Thangavel', 
    'Udayakumar', 'Velu', 'Selvam', 'Karthik', 'Suresh', 'Ramesh', 'Arun', 'Murugan', 'Kanan', 
    'Raja', 'Vijay', 'Senthil', 'Prabhu', 'Raman', 'Srinivasan', 'Krishnan', 'Raghavan', 'Sundar'
]

LAST_NAMES = [
    'Pillai', 'Gounder', 'Naicker', 'Thevar', 'Iyer', 'Iyengar', 'Mudaliar', 'Chettiar', 'Reddy', 
    'Rao', 'Kumar', 'Rajan', 'Devan', 'Mani', 'Selvan', 'Prakash', 'Babu', 'Murthy', 'Nath', 
    'Saran', 'Dhar', 'Prasad', 'Velan', 'Sekar', 'Pandian'
]

DISTRICTS = [
    'Madurai', 'Chennai', 'Coimbatore', 'Tiruchirappalli', 'Salem', 'Tirunelveli', 'Thanjavur', 
    'Vellore', 'Erode', 'Dindigul', 'Thoothukudi', 'Nagercoil', 'Kanchipuram', 'Tiruvannamalai', 
    'Cuddalore', 'Karur', 'Namakkal', 'Pudukkottai', 'Sivaganga', 'Virudhunagar', 'Theni'
]

def seed_full_dataset():
    kaggle_csv_path = 'data/raw/Crop_recommendation.csv'
    if not os.path.exists(kaggle_csv_path):
        print(f"❌ Kaggle dataset not found at {kaggle_csv_path}. Run download_kaggle.py first.")
        return
        
    df_kaggle = pd.read_csv(kaggle_csv_path)
    print(f"✓ Ingesting Kaggle dataset: {len(df_kaggle)} rows found.")
    
    conn = sqlite3.connect(DB_PATH)
    
    # Recreate tables to clean the slate
    conn.execute('DROP TABLE IF EXISTS farmers')
    conn.execute('''
    CREATE TABLE farmers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mobile TEXT UNIQUE,
        name TEXT,
        district TEXT,
        land_acres REAL,
        soil_ph REAL,
        ndvi REAL,
        dcs_score REAL,
        nitrogen REAL,
        phosphorus REAL,
        potassium REAL,
        humidity REAL,
        rainfall REAL,
        crop TEXT
    )
    ''')
    
    # Define our 5 core farmers
    core_farmers = [
        {"mobile": "9176543210", "name": "Raj Kumar", "district": "Madurai", "crop_label": "rice"},
        {"mobile": "9287654321", "name": "Priya Singh", "district": "Chennai", "crop_label": "maize"},
        {"mobile": "9398765432", "name": "Arjun Patel", "district": "Coimbatore", "crop_label": "cotton"},
        {"mobile": "9409876543", "name": "Lakshmi Devi", "district": "Tiruchirappalli", "crop_label": "coconut"},
        {"mobile": "9510987654", "name": "Vikram Sharma", "district": "Salem", "crop_label": "coffee"}
    ]
    
    seeded_records = []
    generated_mobiles = set()
    used_row_indices = set()
    
    # Import calculate_dcs inside function to avoid circular references
    from risk_model import calculate_dcs
    
    # 1. Seed the 5 core farmers dynamically with authentic random matching crop rows
    print("⏳ Seeding the 5 primary Tamil Nadu farmers from Kaggle crop rows...")
    for farmer in core_farmers:
        mobile = farmer["mobile"]
        generated_mobiles.add(mobile)
        
        # Query matching Kaggle crop labels
        crop_rows = df_kaggle[df_kaggle['label'].str.lower() == farmer['crop_label'].lower()]
        
        # Select row dynamically
        if len(crop_rows) > 0:
            sampled_idx = random.choice(crop_rows.index.tolist())
            used_row_indices.add(sampled_idx)
            row = crop_rows.loc[sampled_idx]
        else:
            raise ValueError(f"No rows matching crop label '{farmer['crop_label']}' found in Kaggle dataset.")
            
        land_acres = round(random.uniform(2.5, 8.5), 2)
        ndvi = round(random.uniform(0.70, 0.95), 2)
        
        farmer_payload = {
            "name": farmer["name"],
            "land_acres": land_acres,
            "district": farmer["district"],
            "soil_ph": float(row["ph"]),
            "ndvi": ndvi,
            "nitrogen": float(row["N"]),
            "phosphorus": float(row["P"]),
            "potassium": float(row["K"]),
            "humidity": float(row["humidity"]),
            "rainfall": float(row["rainfall"]),
            "crop": row["label"].capitalize()
        }
        dcs_res = calculate_dcs(farmer_payload)
        dcs_score = dcs_res["dcs_percent"]
        
        seeded_records.append((
            mobile,
            farmer["name"],
            farmer["district"],
            land_acres,
            float(row["ph"]),
            ndvi,
            dcs_score,
            float(row["N"]),
            float(row["P"]),
            float(row["K"]),
            float(row["humidity"]),
            float(row["rainfall"]),
            row["label"].capitalize()
        ))
        
    # 2. Seed the remaining 2,195 rows from Kaggle
    print("⏳ Processing the remaining 2,195 Kaggle crop recommendation rows...")
    for idx, row in df_kaggle.iterrows():
        # Skip if this specific row was already consumed by core farmers
        if idx in used_row_indices:
            continue
            
        while True:
            mobile = f"91{random.randint(60000000, 99999999)}"
            if mobile not in generated_mobiles:
                generated_mobiles.add(mobile)
                break
                
        # Generate realistic Tamil profile
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        district = random.choice(DISTRICTS)
        land_acres = round(random.uniform(1.2, 8.5), 2)
        ndvi = round(random.uniform(0.42, 0.95), 2)
        
        farmer_payload = {
            "name": name,
            "land_acres": land_acres,
            "district": district,
            "soil_ph": float(row["ph"]),
            "ndvi": ndvi,
            "nitrogen": float(row["N"]),
            "phosphorus": float(row["P"]),
            "potassium": float(row["K"]),
            "humidity": float(row["humidity"]),
            "rainfall": float(row["rainfall"]),
            "crop": row["label"].capitalize()
        }
        dcs_res = calculate_dcs(farmer_payload)
        dcs_score = dcs_res["dcs_percent"]
        
        seeded_records.append((
            mobile,
            name,
            district,
            land_acres,
            float(row["ph"]),
            ndvi,
            dcs_score,
            float(row["N"]),
            float(row["P"]),
            float(row["K"]),
            float(row["humidity"]),
            float(row["rainfall"]),
            row["label"].capitalize()
        ))
        
    # Insert in batch
    cursor = conn.cursor()
    cursor.executemany('''
        INSERT INTO farmers (
            mobile, name, district, land_acres, soil_ph, ndvi, dcs_score, 
            nitrogen, phosphorus, potassium, humidity, rainfall, crop
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', seeded_records)
    
    conn.commit()
    
    # Verify count
    total_count = conn.execute("SELECT COUNT(*) FROM farmers").fetchone()[0]
    conn.close()
    
    print(f"🎉 SUCCESS! Seeding complete. SQLite 'farmers' table now contains {total_count} live records!")

if __name__ == "__main__":
    seed_full_dataset()
