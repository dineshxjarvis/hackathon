"""
AgriFlow ZIP Dataset Ingestor & Reseeding Utility
This script handles the extraction, validation, and database ingestion of custom crop recommendation datasets provided as ZIP files.
"""
import os
import sys
import zipfile
import shutil
import glob
import pandas as pd
import subprocess

# Configure standard paths
TEMP_EXTRACT_DIR = "data/temp_extract"
RAW_DATA_PATH = "data/raw/Crop_recommendation.csv"
DB_SEED_SCRIPT = "db_seed_all.py"

def print_banner():
    print("=" * 60)
    print("🌾 AgriFlow Custom ZIP Dataset Inporter & Reseeder")
    print("=" * 60)

def extract_and_import(zip_path: str):
    if not os.path.exists(zip_path):
        print(f"❌ Error: ZIP file not found at: {zip_path}")
        return False
        
    print(f"⏳ Step 1: Extracting ZIP archive: {zip_path}...")
    try:
        # Recreate clean temporary extraction directory
        if os.path.exists(TEMP_EXTRACT_DIR):
            shutil.rmtree(TEMP_EXTRACT_DIR)
        os.makedirs(TEMP_EXTRACT_DIR, exist_ok=True)
        
        # Extract files safely
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(TEMP_EXTRACT_DIR)
            
        print("✅ Extraction complete.")
    except Exception as e:
        print(f"❌ Extraction error: {e}")
        return False
        
    print("⏳ Step 2: Locating agricultural dataset CSV...")
    # Find all CSV files recursively in the extracted path
    csv_files = glob.glob(os.path.join(TEMP_EXTRACT_DIR, "**", "*.csv"), recursive=True)
    if not csv_files:
        print("❌ Error: No CSV files found inside the ZIP archive.")
        cleanup()
        return False
        
    # Auto-detect target CSV
    target_csv = None
    if len(csv_files) == 1:
        target_csv = csv_files[0]
        print(f"✓ Found CSV file: {os.path.basename(target_csv)}")
    else:
        # If multiple CSVs, prioritize names matching 'crop' or 'recommendation'
        for f in csv_files:
            name = os.path.basename(f).lower()
            if "crop" in name or "recommendation" in name:
                target_csv = f
                break
        if not target_csv:
            target_csv = csv_files[0]
        print(f"✓ Multiple CSVs found. Selected best candidate: {os.path.basename(target_csv)}")
        
    print("⏳ Step 3: Validating dataset structure...")
    try:
        df = pd.read_csv(target_csv)
        # Check required columns
        required_cols = {"N", "P", "K", "ph", "humidity", "rainfall", "label"}
        missing_cols = required_cols - set(df.columns)
        
        if missing_cols:
            # Fallback checking case-insensitive column names
            lower_cols = {c.lower() for c in df.columns}
            missing_lower = {c.lower() for c in required_cols} - lower_cols
            if missing_lower:
                print(f"❌ Error: Selected CSV is missing required crop recommendation parameters.")
                print(f"Missing columns: {missing_cols}")
                cleanup()
                return False
            else:
                # Rename columns dynamically to standard uppercase
                rename_map = {}
                for col in df.columns:
                    for req in required_cols:
                        if col.lower() == req.lower():
                            rename_map[col] = req
                df.rename(columns=rename_map, inplace=True)
                df.to_csv(target_csv, index=False)
                print("✓ Corrected column casing to standard (N, P, K, ph, humidity, rainfall, label).")
                
        print(f"✅ Validation successful. Valid crop recommendation dataset loaded with {len(df)} rows.")
    except Exception as e:
        print(f"❌ Validation error: {e}")
        cleanup()
        return False
        
    print("⏳ Step 4: Overwriting active raw dataset...")
    try:
        os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
        shutil.copy(target_csv, RAW_DATA_PATH)
        print(f"✓ Copied and replaced: {RAW_DATA_PATH}")
    except Exception as e:
        print(f"❌ Copying dataset error: {e}")
        cleanup()
        return False
        
    print("⏳ Step 5: Reseeding AgriFlow SQLite database dynamically...")
    try:
        # Call db_seed_all.py script using subprocess with -X utf8 to avoid print errors
        result = subprocess.run([sys.executable, "-X", "utf8", DB_SEED_SCRIPT], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Reseeding completed successfully!")
            print(result.stdout)
        else:
            print("❌ Reseeding failed during execution:")
            print(result.stderr)
            cleanup()
            return False
    except Exception as e:
        print(f"❌ Triggering reseeder error: {e}")
        cleanup()
        return False
        
    cleanup()
    print("🎉 SUCCESS! Your custom dataset has been fully imported and reseeded in AgriFlow!")
    return True

def cleanup():
    if os.path.exists(TEMP_EXTRACT_DIR):
        try:
            shutil.rmtree(TEMP_EXTRACT_DIR)
        except Exception:
            pass

if __name__ == "__main__":
    print_banner()
    if len(sys.argv) < 2:
        print("💡 Usage: python import_zip.py <path_to_zip_file>")
        print("Example: python import_zip.py my_crop_dataset.zip\n")
        # Prompt user if run interactively
        try:
            zip_in = input("Enter ZIP file path to import: ").strip()
            if zip_in:
                extract_and_import(zip_in)
        except KeyboardInterrupt:
            print("\nCancelled.")
    else:
        extract_and_import(sys.argv[1])
