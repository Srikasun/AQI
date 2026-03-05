"""
Data Collection Script for AQI Prediction System
Collects historical air quality data from OpenAQ API
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import json
import sys

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 70)
print("AQI Data Collection Script")
print("=" * 70)

# Configuration
CITIES = [
    'Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata',
    'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow',
    'Surat', 'Kanpur', 'Nagpur', 'Indore', 'Bhopal',
    'Visakhapatnam', 'Patna', 'Vadodara', 'Ghaziabad', 'Ludhiana'
]

PARAMETERS = ['pm25', 'pm10', 'no2', 'so2', 'o3', 'co']

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2026, 3, 4)  # Up to today

OUTPUT_DIR = 'data/collected/'

# Create output directory
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

def collect_openaq_data(city, parameter, start_date, end_date):
    """
    Collect data from OpenAQ API
    
    Args:
        city: City name
        parameter: Pollutant parameter (pm25, pm10, etc.)
        start_date: Start date
        end_date: End date
    
    Returns:
        DataFrame with collected data
    """
    
    base_url = "https://api.openaq.org/v2/measurements"
    
    all_data = []
    current_date = start_date
    
    print(f"\nCollecting {parameter} data for {city}...")
    
    while current_date <= end_date:
        # OpenAQ limits to 90 days per request
        chunk_end = min(current_date + timedelta(days=90), end_date)
        
        params = {
            "country": "IN",
            "city": city,
            "parameter": parameter,
            "date_from": current_date.strftime("%Y-%m-%d"),
            "date_to": chunk_end.strftime("%Y-%m-%d"),
            "limit": 10000
        }
        
        try:
            response = requests.get(base_url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                all_data.extend(results)
                print(f"   [OK] {current_date.strftime('%Y-%m-%d')} to {chunk_end.strftime('%Y-%m-%d')}: {len(results)} records")
            else:
                print(f"   [ERROR] Status {response.status_code}")
            
            # Rate limiting - be nice to the API
            time.sleep(1)
            
        except Exception as e:
            print(f"   [ERROR] {e}")
        
        current_date = chunk_end + timedelta(days=1)
    
    print(f"   Total collected: {len(all_data)} records")
    
    return pd.DataFrame(all_data)

def process_data(df):
    """Process and clean collected data"""
    
    if len(df) == 0:
        return df
    
    # Extract relevant columns
    processed = pd.DataFrame({
        'date': pd.to_datetime(df['date'].apply(lambda x: x.get('utc') if isinstance(x, dict) else x)),
        'location': df['location'],
        'city': df['city'],
        'country': df['country'],
        'parameter': df['parameter'],
        'value': df['value'],
        'unit': df['unit'],
        'latitude': df['coordinates'].apply(lambda x: x.get('latitude') if isinstance(x, dict) else None),
        'longitude': df['coordinates'].apply(lambda x: x.get('longitude') if isinstance(x, dict) else None)
    })
    
    # Remove duplicates
    processed = processed.drop_duplicates(subset=['date', 'location', 'parameter'])
    
    # Sort by date
    processed = processed.sort_values('date')
    
    return processed

def aggregate_daily(df):
    """Aggregate hourly data to daily averages"""
    
    if len(df) == 0:
        return df
    
    df['date_only'] = df['date'].dt.date
    
    daily = df.groupby(['date_only', 'location', 'city', 'parameter']).agg({
        'value': 'mean',
        'latitude': 'first',
        'longitude': 'first'
    }).reset_index()
    
    daily = daily.rename(columns={'date_only': 'date'})
    
    return daily

# Main collection loop
print("\nStarting data collection...")
print(f"   Cities: {len(CITIES)}")
print(f"   Parameters: {len(PARAMETERS)}")
print(f"   Date range: {START_DATE.strftime('%Y-%m-%d')} to {END_DATE.strftime('%Y-%m-%d')}")
print(f"   Expected samples: ~{len(CITIES) * (END_DATE - START_DATE).days}")

all_collected_data = []

for city in CITIES:
    city_data = {}
    
    for parameter in PARAMETERS:
        df = collect_openaq_data(city, parameter, START_DATE, END_DATE)
        
        if len(df) > 0:
            processed = process_data(df)
            daily = aggregate_daily(processed)
            city_data[parameter] = daily
            
            # Save individual parameter file
            filename = f"{OUTPUT_DIR}{city}_{parameter}_{START_DATE.year}_{END_DATE.year}.csv"
            daily.to_csv(filename, index=False)
            print(f"   Saved: {filename}")
    
    # Merge all parameters for this city
    if city_data:
        # Pivot to wide format
        merged = None
        for param, df in city_data.items():
            df_pivot = df.pivot_table(
                index=['date', 'location', 'city', 'latitude', 'longitude'],
                columns='parameter',
                values='value'
            ).reset_index()
            
            if merged is None:
                merged = df_pivot
            else:
                merged = merged.merge(df_pivot, on=['date', 'location', 'city', 'latitude', 'longitude'], how='outer')
        
        if merged is not None:
            # Save merged city file
            filename = f"{OUTPUT_DIR}{city}_all_parameters_{START_DATE.year}_{END_DATE.year}.csv"
            merged.to_csv(filename, index=False)
            print(f"\n   [OK] Merged file saved: {filename}")
            print(f"   {len(merged)} daily records for {city}\n")
            
            all_collected_data.append(merged)

# Merge all cities
if all_collected_data:
    print("\n" + "=" * 70)
    print("Merging all cities...")
    
    final_df = pd.concat(all_collected_data, ignore_index=True)
    
    # Save final merged file
    final_filename = f"{OUTPUT_DIR}all_cities_{START_DATE.year}_{END_DATE.year}.csv"
    final_df.to_csv(final_filename, index=False)
    
    print(f"\n[OK] Final dataset saved: {final_filename}")
    print(f"   Total samples: {len(final_df)}")
    print(f"   Date range: {final_df['date'].min()} to {final_df['date'].max()}")
    print(f"   Cities: {final_df['city'].nunique()}")
    print(f"   Locations: {final_df['location'].nunique()}")
    
    # Summary statistics
    print("\nSummary Statistics:")
    print(final_df.describe())
    
    # Data completeness
    print("\nData Completeness:")
    for col in ['pm25', 'pm10', 'no2', 'so2', 'o3', 'co']:
        if col in final_df.columns:
            completeness = (final_df[col].notna().sum() / len(final_df)) * 100
            print(f"   {col.upper()}: {completeness:.1f}%")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] Data Collection Complete!")
    print("=" * 70)
    
    print("\nNext Steps:")
    print("   1. Review collected data in:", OUTPUT_DIR)
    print("   2. Merge with existing dataset")
    print("   3. Add meteorological data (NASA MERRA-2)")
    print("   4. Retrain models: python models/train_lstm.py")
    print("   5. Test improved forecasting")
    
else:
    print("\n[ERROR] No data collected. Check your internet connection and try again.")

print("\nTips:")
print("   • OpenAQ data is free but rate-limited")
print("   • Collection takes 30-60 minutes for 2 years")
print("   • For faster collection, use CPCB API (requires key)")
print("   • Add NASA MERRA-2 data for meteorological features")
