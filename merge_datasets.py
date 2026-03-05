
import pandas as pd
from pathlib import Path

print("Merging datasets...")

# Load existing data
existing_file = Path('data/processed_data/final_ml_dataset.csv')
if existing_file.exists():
    df_existing = pd.read_csv(existing_file)
    print(f"Existing data: {len(df_existing)} samples")
else:
    df_existing = None
    print("No existing data found")

# Load collected data
collected_dir = Path('data/collected')
merged_files = list(collected_dir.glob('all_cities_*.csv'))

if merged_files:
    df_new = pd.read_csv(merged_files[0])
    print(f"New data: {len(df_new)} samples")
    
    # Combine if both exist
    if df_existing is not None:
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
        df_combined = df_combined.drop_duplicates()
        print(f"Combined: {len(df_combined)} samples")
    else:
        df_combined = df_new
    
    # Save
    output_file = 'data/processed_data/final_ml_dataset_updated.csv'
    df_combined.to_csv(output_file, index=False)
    print(f"Saved to: {output_file}")
else:
    print("No new data to merge")
