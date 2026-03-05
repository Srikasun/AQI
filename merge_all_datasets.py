"""
Merge All Datasets Script
Combines data from multiple sources:
1. Original dataset (30 samples)
2. Newly collected real data
3. Manual CSV downloads
4. Any other sources
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

print("=" * 80)
print("MERGING ALL DATASETS")
print("=" * 80)

all_dataframes = []

# ============================================================================
# 1. Load Original Dataset
# ============================================================================
print("\n1. Loading original dataset...")
original_file = 'data/processed_data/final_ml_dataset.csv'

if os.path.exists(original_file):
    df_original = pd.read_csv(original_file)
    df_original['From Date'] = pd.to_datetime(df_original['From Date'])
    df_original['source'] = 'original'
    all_dataframes.append(df_original)
    print(f"   ✅ Original: {len(df_original)} samples")
else:
    print(f"   ⚠️  Original dataset not found")

# ============================================================================
# 2. Load Newly Collected Real Data
# ============================================================================
print("\n2. Loading newly collected real data...")
real_data_dir = 'data/real_collected/'

if os.path.exists(real_data_dir):
    real_files = [f for f in os.listdir(real_data_dir) if f.endswith('.csv')]
    
    for file in real_files:
        try:
            df = pd.read_csv(os.path.join(real_data_dir, file))
            df['date'] = pd.to_datetime(df['date'])
            df['source'] = f'real_{file}'
            all_dataframes.append(df)
            print(f"   ✅ {file}: {len(df)} samples")
        except Exception as e:
            print(f"   ❌ Error loading {file}: {e}")
else:
    print(f"   ⚠️  No real data directory found")

# ============================================================================
# 3. Load Manual CSV Downloads
# ============================================================================
print("\n3. Loading manual CSV downloads...")
manual_dir = 'data/manual_downloads/'

if os.path.exists(manual_dir):
    manual_files = [f for f in os.listdir(manual_dir) if f.endswith('.csv')]
    
    for file in manual_files:
        try:
            df = pd.read_csv(os.path.join(manual_dir, file))
            # Try to parse date column (flexible)
            date_cols = [col for col in df.columns if 'date' in col.lower()]
            if date_cols:
                df['date'] = pd.to_datetime(df[date_cols[0]])
            df['source'] = f'manual_{file}'
            all_dataframes.append(df)
            print(f"   ✅ {file}: {len(df)} samples")
        except Exception as e:
            print(f"   ❌ Error loading {file}: {e}")
else:
    print(f"   ⚠️  No manual downloads directory found")
    print(f"   Create: {manual_dir}")

# ============================================================================
# 4. Load Augmented Data (if exists)
# ============================================================================
print("\n4. Checking for augmented data...")
augmented_file = 'data/processed_data/augmented_dataset.csv'

if os.path.exists(augmented_file):
    response = input("   Augmented data found. Include it? (y/n): ")
    if response.lower() == 'y':
        df_aug = pd.read_csv(augmented_file)
        df_aug['From Date'] = pd.to_datetime(df_aug['From Date'])
        df_aug['source'] = 'augmented'
        all_dataframes.append(df_aug)
        print(f"   ✅ Augmented: {len(df_aug)} samples")
    else:
        print("   ⏭️  Skipping augmented data")
else:
    print("   ℹ️  No augmented data found")

# ============================================================================
# MERGE AND STANDARDIZE
# ============================================================================
print("\n" + "=" * 80)
print("MERGING AND STANDARDIZING")
print("=" * 80)

if not all_dataframes:
    print("❌ No data to merge!")
    exit(1)

# Standardize column names
def standardize_columns(df):
    """Standardize column names across datasets"""
    column_mapping = {
        'date': 'From Date',
        'Date': 'From Date',
        'pm25': 'PM2_5',
        'pm2.5': 'PM2_5',
        'PM2.5': 'PM2_5',
        'pm10': 'PM10',
        'PM10': 'PM10',
        'no2': 'NO2',
        'NO2': 'NO2',
        'so2': 'SO2',
        'SO2': 'SO2',
        'o3': 'Ozone',
        'O3': 'Ozone',
        'ozone': 'Ozone',
        'co': 'CO',
        'CO': 'CO',
        'City': 'Station',
        'city': 'Station',
        'State': 'State',
        'state': 'State',
        'latitude': 'Latitude',
        'Latitude': 'Latitude',
        'longitude': 'Longitude',
        'Longitude': 'Longitude',
    }
    
    df = df.rename(columns=column_mapping)
    return df

# Standardize all dataframes
standardized_dfs = []
for df in all_dataframes:
    df_std = standardize_columns(df)
    standardized_dfs.append(df_std)

# Find common columns
all_columns = set()
for df in standardized_dfs:
    all_columns.update(df.columns)

print(f"\nTotal unique columns across all sources: {len(all_columns)}")

# Essential columns
essential_cols = ['From Date', 'Station', 'State', 'Latitude', 'Longitude', 
                  'PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']

# Merge all dataframes
print("\nMerging dataframes...")
df_merged = pd.concat(standardized_dfs, ignore_index=True, sort=False)

print(f"   Total rows before deduplication: {len(df_merged)}")

# Remove duplicates
if 'From Date' in df_merged.columns and 'Station' in df_merged.columns:
    df_merged = df_merged.drop_duplicates(subset=['From Date', 'Station'], keep='first')
    print(f"   Total rows after deduplication: {len(df_merged)}")

# Sort by date
if 'From Date' in df_merged.columns:
    df_merged = df_merged.sort_values('From Date')

# Add missing temporal features
if 'From Date' in df_merged.columns:
    df_merged['From Date'] = pd.to_datetime(df_merged['From Date'])
    if 'Year' not in df_merged.columns:
        df_merged['Year'] = df_merged['From Date'].dt.year
    if 'Month' not in df_merged.columns:
        df_merged['Month'] = df_merged['From Date'].dt.month
    if 'Day' not in df_merged.columns:
        df_merged['Day'] = df_merged['From Date'].dt.day
    if 'Weekday' not in df_merged.columns:
        df_merged['Weekday'] = df_merged['From Date'].dt.weekday

# Fill missing To Date
if 'To Date' not in df_merged.columns and 'From Date' in df_merged.columns:
    df_merged['To Date'] = df_merged['From Date'] + pd.Timedelta(days=1)

# ============================================================================
# SAVE MERGED DATASET
# ============================================================================
print("\n" + "=" * 80)
print("SAVING MERGED DATASET")
print("=" * 80)

output_file = 'data/processed_data/complete_merged_dataset.csv'
df_merged.to_csv(output_file, index=False)

print(f"\n✅ Saved to: {output_file}")

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================
print("\n" + "=" * 80)
print("DATASET SUMMARY")
print("=" * 80)

print(f"\n📊 Overall Statistics:")
print(f"   Total samples: {len(df_merged)}")

if 'From Date' in df_merged.columns:
    print(f"   Date range: {df_merged['From Date'].min()} to {df_merged['From Date'].max()}")
    days_span = (df_merged['From Date'].max() - df_merged['From Date'].min()).days
    print(f"   Time span: {days_span} days")

if 'Station' in df_merged.columns:
    print(f"   Cities/Stations: {df_merged['Station'].nunique()}")

if 'State' in df_merged.columns:
    print(f"   States: {df_merged['State'].nunique()}")

if 'source' in df_merged.columns:
    print(f"\n📈 Data by Source:")
    for source in df_merged['source'].unique():
        count = len(df_merged[df_merged['source'] == source])
        percentage = (count / len(df_merged)) * 100
        print(f"   {source}: {count} samples ({percentage:.1f}%)")

# Check data completeness
print(f"\n📊 Data Completeness:")
for col in essential_cols:
    if col in df_merged.columns:
        completeness = (df_merged[col].notna().sum() / len(df_merged)) * 100
        print(f"   {col}: {completeness:.1f}%")

# ============================================================================
# NEXT STEPS
# ============================================================================
print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)

print("\n1. Update training scripts to use merged data:")
print("   Edit models/train_models.py")
print("   Change DATA_PATH to 'data/processed_data/complete_merged_dataset.csv'")

print("\n2. Retrain all models:")
print("   cd models")
print("   python train_models.py")
print("   python train_lstm.py")

print("\n3. Test improved forecasting:")
print("   cd ../website/Backend")
print("   node server.js")
print("   # Test forecast page")

print("\n💡 Expected Improvements:")
print(f"   • Dataset size: {len(df_merged)} samples (vs 30 before)")
print(f"   • Improvement: {len(df_merged) / 30:.1f}x more data")
print("   • LSTM accuracy: 3-5x better")
print("   • More stable predictions")
print("   • Higher confidence scores")

print("\n✅ Merge complete!")
