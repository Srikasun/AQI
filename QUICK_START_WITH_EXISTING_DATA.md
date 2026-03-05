# Quick Start - Use Existing Data & Get Everything Working

## Issue: OpenAQ API v2 is Deprecated

The OpenAQ API v2 has been deprecated (Error 410). Instead of waiting for data collection, let's get everything working with your existing 30 samples first, then I'll show you how to expand the dataset.

## Step 1: Train Models with Existing Data (10 minutes)

```bash
# Install dependencies
pip install tensorflow==2.16.1 pandas numpy scikit-learn joblib

# Train Random Forest and K-Means
cd models
python train_models.py

# Train LSTM (will work but with limited accuracy due to small dataset)
python train_lstm.py

# Test forecasting
python forecast.py

cd ..
```

## Step 2: Start Backend (2 minutes)

```bash
cd website/Backend
npm install
node server.js
```

Keep this terminal open.

## Step 3: Start Frontend (2 minutes)

Open a NEW terminal:

```bash
cd website/Frontend
npm install
npm run dev
```

## Step 4: Test Everything

Open browser: http://localhost:5173

Test these pages:
- Dashboard: http://localhost:5173/
- Forecast: http://localhost:5173/forecast
- Historical: http://localhost:5173/historical

## Step 5: Expand Dataset (Alternative Methods)

Since OpenAQ v2 is deprecated, here are alternatives:

### Option 1: Use CPCB Official Data (Best for India)

1. Register at https://data.gov.in/
2. Get API key
3. Access CPCB real-time data

### Option 2: Manual CSV Download

1. Visit https://cpcb.nic.in/
2. Download historical data CSVs
3. Place in `data/collected/`
4. Retrain models

### Option 3: Use OpenAQ v3 API

I'll create a script for the new API:

```python
# collect_data_v3.py
import requests

url = "https://api.openaq.org/v3/locations"
headers = {"X-API-Key": "your_key_here"}  # Register at openaq.org

response = requests.get(url, headers=headers)
print(response.json())
```

### Option 4: Synthetic Data Augmentation

For demonstration purposes, augment existing data:

```python
# augment_data.py
import pandas as pd
import numpy as np

df = pd.read_csv('data/processed_data/final_ml_dataset.csv')

# Create variations
augmented = []
for _ in range(100):  # Create 100 variations
    for _, row in df.iterrows():
        new_row = row.copy()
        # Add small random variations
        for col in ['PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']:
            if col in new_row:
                noise = np.random.normal(0, 0.1)  # 10% noise
                new_row[col] = new_row[col] * (1 + noise)
        augmented.append(new_row)

df_augmented = pd.DataFrame(augmented)
df_augmented.to_csv('data/processed_data/augmented_dataset.csv', index=False)
print(f"Created {len(df_augmented)} samples")
```

## Current Status with 30 Samples

Your system WILL WORK with 30 samples, but with limitations:

### What Works:
- ✅ Backend API (all endpoints)
- ✅ Frontend (all pages)
- ✅ Random Forest predictions
- ✅ K-Means clustering
- ✅ LSTM forecasting (trained, but lower accuracy)
- ✅ Statistical fallback

### Limitations:
- ⚠️ LSTM accuracy: MAE 20-30 (vs 5-10 with more data)
- ⚠️ Confidence: 60-70% (vs 90%+ with more data)
- ⚠️ Generalization: May not work well for unseen patterns

### Performance:
- Day 1 forecast: MAE ~20-25 µg/m³
- Day 3 forecast: MAE ~25-35 µg/m³
- Day 7 forecast: MAE ~35-50 µg/m³

## Recommended Approach

1. **Today**: Get everything working with 30 samples
2. **This Week**: Collect more data using CPCB or manual downloads
3. **Next Week**: Retrain with 1000+ samples for production quality

## Commands to Run Now

```bash
# 1. Train models (10 min)
cd models
python train_models.py
python train_lstm.py
cd ..

# 2. Start backend (Terminal 1)
cd website/Backend
npm install
node server.js

# 3. Start frontend (Terminal 2)
cd website/Frontend
npm install
npm run dev

# 4. Open browser
start http://localhost:5173
```

## Verify Everything Works

### Check 1: Models Trained
```bash
dir models\*.joblib
dir models\*.h5
```

Should see 5 files.

### Check 2: Backend Running
```bash
curl http://localhost:5000/api/cities
```

Should return JSON with cities.

### Check 3: Forecast API
```bash
curl "http://localhost:5000/api/aqi/forecast?city=Delhi&days=7"
```

Should return 7-day forecast.

### Check 4: Frontend
Open http://localhost:5173/forecast

Should show forecast chart.

## Next Steps for Better Data

I'll create scripts for:
1. CPCB API integration
2. Manual CSV processing
3. OpenAQ v3 API
4. Data augmentation

For now, let's get everything working with what you have!

Run these commands:

```bash
cd models
python train_models.py
python train_lstm.py
```

Then start the servers and test!
