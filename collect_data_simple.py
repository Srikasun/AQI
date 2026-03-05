"""
Simple Data Collection Script - Windows Compatible
Collects AQI data from OpenAQ for 2024-2026
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

print("=" * 70)
print("AQI Data Collection - 2024-2026")
print("=" * 70)

# Configuration
CITIES = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata']
PARAMETERS = ['pm25', 'pm10']
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2026, 3, 4)
OUTPUT_DIR = 'data/collected/'

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\nCollecting data for {len(CITIES)} cities")
print(f"Date range: {START_DATE.date()} to {END_DATE.date()}")
print(f"This will take 10-20 minutes...\n")

all_data = []

for city in CITIES:
    print(f"\n[{city}]")
    
    for parameter in PARAMETERS:
        print(f"  Collecting {parameter}...", end=" ")
        
        try:
            url = "https://api.openaq.org/v2/measurements"
            params = {
                "country": "IN",
                "city": city,
                "parameter": parameter,
                "date_from": START_DATE.strftime("%Y-%m-%d"),
                "date_to": END_DATE.strftime("%Y-%m-%d"),
                "limit": 10000
            }
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                
                if results:
                    for item in results:
                        try:
                            all_data.append({
                                'city': city,
                                'parameter': parameter,
                                'value': item.get('value'),
                                'date': item.get('date', {}).get('utc') if isinstance(item.get('date'), dict) else item.get('date'),
                                'location': item.get('location'),
                                'latitude': item.get('coordinates', {}).get('latitude') if isinstance(item.get('coordinates'), dict) else None,
                                'longitude': item.get('coordinates', {}).get('longitude') if isinstance(item.get('coordinates'), dict) else None
                            })
                        except:
                            pass
                    
                    print(f"OK ({len(results)} records)")
                else:
                    print("No data")
            else:
                print(f"Error {response.status_code}")
            
            time.sleep(1)  # Rate limiting
            
        except Exception as e:
            print(f"Failed: {e}")

print(f"\n\nTotal records collected: {len(all_data)}")

if all_data:
    # Convert to DataFrame
    df = pd.DataFrame(all_data)
    
    # Convert date
    df['date'] = pd.to_datetime(df['date'])
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['city', 'parameter', 'date', 'location'])
    
    # Sort
    df = df.sort_values(['city', 'date'])
    
    # Save
    output_file = f"{OUTPUT_DIR}collected_data_{START_DATE.year}_{END_DATE.year}.csv"
    df.to_csv(output_file, index=False)
    
    print(f"\n[SUCCESS] Data saved to: {output_file}")
    print(f"Total samples: {len(df)}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Cities: {df['city'].nunique()}")
    
    # Summary by city
    print("\nSummary by city:")
    for city in df['city'].unique():
        city_data = df[df['city'] == city]
        print(f"  {city}: {len(city_data)} records")
    
    # Summary by parameter
    print("\nSummary by parameter:")
    for param in df['parameter'].unique():
        param_data = df[df['parameter'] == param]
        print(f"  {param}: {len(param_data)} records")
    
    print("\n" + "=" * 70)
    print("Next steps:")
    print("  1. Check the collected data in:", OUTPUT_DIR)
    print("  2. Train models: cd models && python train_models.py")
    print("  3. Train LSTM: cd models && python train_lstm.py")
    print("=" * 70)
    
else:
    print("\n[ERROR] No data collected!")
    print("Possible issues:")
    print("  - No internet connection")
    print("  - OpenAQ API is down")
    print("  - No data available for these cities/dates")
    print("\nTry:")
    print("  - Check internet connection")
    print("  - Try different cities")
    print("  - Try shorter date range")
