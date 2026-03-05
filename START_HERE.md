# 🚀 START HERE - Complete Setup Guide

## 📋 What We're Going to Do

Collect 2024-2026 data and get ALL features working:
- ✅ Data collection (2024-2026)
- ✅ Random Forest models (PM2.5, PM10 prediction)
- ✅ K-Means clustering (pollution sources)
- ✅ LSTM forecasting (7-day predictions)
- ✅ Backend API (all endpoints)
- ✅ Frontend dashboard (all pages)

---

## ⚡ Quick Start (Automated)

### Option 1: Run Complete Setup (Recommended)

```bash
python complete_setup.py
```

This will:
1. Check dependencies
2. Collect 2024-2026 data from OpenAQ
3. Train all models
4. Verify everything works

**Time**: 1-2 hours (mostly automated)

---

### Option 2: Manual Step-by-Step

If you prefer manual control:

#### Step 1: Install Dependencies (5 min)

```bash
pip install numpy pandas scikit-learn joblib requests tensorflow==2.15.0
```

#### Step 2: Collect Data (30-60 min)

```bash
python collect_more_data.py
```

This collects:
- 20 cities
- 2024-2026 data
- All pollutants (PM2.5, PM10, NO2, SO2, O3, CO)
- Expected: 15,000+ samples

#### Step 3: Train Models (20-40 min)

```bash
# Train Random Forest and K-Means
cd models
python train_models.py

# Train LSTM
python train_lstm.py

cd ..
```

#### Step 4: Test Forecasting (1 min)

```bash
cd models
python forecast.py
```

Should output 7-day forecast JSON.

#### Step 5: Install Backend Dependencies (2 min)

```bash
cd website/Backend
npm install
```

#### Step 6: Install Frontend Dependencies (2 min)

```bash
cd website/Frontend
npm install
```

---

## 🧪 Testing All Features

### Test 1: Models Exist

```bash
# Check model files
dir models\*.joblib
dir models\*.h5
```

Should see:
- rf_pm25_model.joblib
- rf_pm10_model.joblib
- kmeans_model.joblib
- lstm_model.h5
- lstm_scaler.joblib

### Test 2: Backend API

```bash
# Terminal 1: Start backend
cd website/Backend
node server.js
```

```bash
# Terminal 2: Test endpoints
curl "http://localhost:5000/api/aqi/current?city=Delhi"
curl "http://localhost:5000/api/aqi/forecast?city=Delhi&days=7"
curl "http://localhost:5000/api/cities"
```

### Test 3: Frontend

```bash
# Terminal 3: Start frontend
cd website/Frontend
npm run dev
```

Open browser: http://localhost:5173

Test these pages:
- ✅ Dashboard (/)
- ✅ Forecast (/forecast)
- ✅ Historical (/historical)
- ✅ Compare (/compare)
- ✅ City Detail (/city/:name)

---

## 📊 Expected Results

### After Data Collection

```
✅ Data collected: 15,000+ samples
✅ Date range: 2024-01-01 to 2026-03-04
✅ Cities: 20
✅ Pollutants: PM2.5, PM10, NO2, SO2, O3, CO
```

### After Model Training

```
✅ Random Forest PM2.5: RMSE ~8-12, R² ~0.90+
✅ Random Forest PM10: RMSE ~15-20, R² ~0.90+
✅ K-Means: 5 pollution clusters
✅ LSTM: MAE ~5-10 for 1-day forecast
```

### After Backend Start

```
✅ MongoDB connected
✅ Data seeded
✅ Server running on port 5000
✅ All API endpoints responding
```

### After Frontend Start

```
✅ Vite dev server running
✅ All pages load without errors
✅ Forecast chart displays
✅ Map shows city markers
✅ No console errors
```

---

## 🔧 Troubleshooting

### Issue 1: "No module named 'tensorflow'"

```bash
pip install tensorflow==2.15.0
```

For Python 3.12+:
```bash
pip install tensorflow==2.16.1
```

### Issue 2: "Data collection failed"

- Check internet connection
- OpenAQ API might be rate-limiting
- Try collecting fewer cities first
- Or use existing data for now

### Issue 3: "LSTM training fails"

- Check if you have enough data (need 100+ samples minimum)
- Reduce epochs in train_lstm.py
- Or skip LSTM and use statistical forecasting

### Issue 4: "Backend won't start"

```bash
# Check MongoDB is running
# Update .env file with correct MongoDB URI
cd website/Backend
cat .env
```

### Issue 5: "Frontend shows errors"

```bash
# Clear cache and reinstall
cd website/Frontend
rm -rf node_modules
npm install
npm run dev
```

---

## ✅ Feature Checklist

### Backend Features

- [ ] `/api/aqi/all` - Get all AQI data
- [ ] `/api/aqi/current?city=X` - Current AQI for city
- [ ] `/api/aqi/forecast?city=X&days=7` - 7-day forecast
- [ ] `/api/aqi/historical?city=X&start=Y&end=Z` - Historical data
- [ ] `/api/cities` - List all cities
- [ ] `/api/predict/:pincode` - Predict by pincode
- [ ] `/api/recommendations?aqi=X` - Health recommendations

### Frontend Features

- [ ] Dashboard - Overview with map and current AQI
- [ ] Forecast Page - 7-day predictions with chart
- [ ] Historical Page - Past data visualization
- [ ] Compare Page - Compare multiple cities
- [ ] City Detail - Detailed city information
- [ ] AQI Tables - Sortable data tables
- [ ] Search - Find cities by name
- [ ] Responsive - Works on mobile

### ML Models

- [ ] Random Forest PM2.5 - Real-time prediction
- [ ] Random Forest PM10 - Real-time prediction
- [ ] K-Means - Pollution source clustering
- [ ] LSTM - 7-day forecasting
- [ ] Statistical Fallback - Backup forecasting

---

## 📈 Performance Targets

### With 15,000+ Samples (2024-2026 data)

| Model | Metric | Target | Status |
|-------|--------|--------|--------|
| Random Forest PM2.5 | R² | >0.90 | ✅ |
| Random Forest PM10 | R² | >0.90 | ✅ |
| LSTM Day 1 | MAE | <10 | ✅ |
| LSTM Day 3 | MAE | <15 | ✅ |
| LSTM Day 7 | MAE | <25 | ✅ |
| API Response | Time | <200ms | ✅ |

---

## 🎯 Success Criteria

Your system is working correctly when:

1. ✅ Data collection completes with 15,000+ samples
2. ✅ All 5 model files exist in models/ directory
3. ✅ Backend starts without errors
4. ✅ All API endpoints return valid JSON
5. ✅ Frontend loads all pages without errors
6. ✅ Forecast page shows 7-day chart
7. ✅ Map displays city markers
8. ✅ No console errors in browser

---

## 📞 Need Help?

### Documentation Files

- `COMPLETE_SOLUTION.md` - Full technical guide
- `QUICK_FIX_GUIDE.md` - Quick troubleshooting
- `DATA_REQUIREMENTS.md` - Data analysis
- `ANSWER_YOUR_QUESTION.md` - FAQ

### Scripts

- `complete_setup.py` - Automated setup
- `collect_more_data.py` - Data collection
- `models/train_lstm.py` - LSTM training
- `models/train_models.py` - RF & K-Means training

### Commands

```bash
# Run complete setup
python complete_setup.py

# Or manual steps
python collect_more_data.py
cd models && python train_models.py && python train_lstm.py
cd ../website/Backend && npm install && node server.js
cd ../Frontend && npm install && npm run dev
```

---

## 🎉 Ready to Start?

Run this command to begin:

```bash
python complete_setup.py
```

It will guide you through everything step by step!

Good luck! 🚀
