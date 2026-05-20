import kagglehub
import shutil
import os
import glob

def download_and_extract():
    print("⏳ Downloading 'atharvaingle/crop-recommendation-dataset' from Kaggle...")
    try:
        # Download latest version
        path = kagglehub.dataset_download("atharvaingle/crop-recommendation-dataset")
        print(f"✅ Downloaded to: {path}")
        
        # Ensure our data directory exists
        os.makedirs("data/raw", exist_ok=True)
        
        # Search for CSV files in the downloaded path
        csv_files = glob.glob(os.path.join(path, "*.csv"))
        if not csv_files:
            # Check subdirectories
            csv_files = glob.glob(os.path.join(path, "**", "*.csv"), recursive=True)
            
        if csv_files:
            source_csv = csv_files[0]
            target_csv = "data/raw/Crop_recommendation.csv"
            shutil.copy(source_csv, target_csv)
            print(f"🎉 Successfully copied dataset to local workspace: {target_csv}")
            
            # Inspect the first few rows to verify
            import pandas as pd
            df = pd.read_csv(target_csv)
            print("\n📊 First 5 rows of the authentic Kaggle dataset:")
            print(df.head())
            print(f"\nTotal rows loaded: {len(df)}")
        else:
            print("❌ No CSV file found in the downloaded dataset.")
            
    except Exception as e:
        print(f"❌ Error downloading/extracting dataset: {e}")

if __name__ == "__main__":
    download_and_extract()
