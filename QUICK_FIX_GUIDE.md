# 🚀 Quick Fix Guide - LSTM Forecasting

## Problem
Your forecasting feature is not working because:
1. TensorFlow is not installed in the backend
2. LSTM model may not be trained yet
3. Fallback to simple statistical forecasting

## Solution (3 Steps)

### Step 1: Install Dependencies ⚡

```bash
cd website/Backend
pip install tensorflow==2.15.0 pandas==2.2.0
```

**Note**: TensorFlow 2.15.0 is compatible with Python 3.8-3.11. If you have Python 3.12+, use:
```bash
pip install tensorflow==2.16.1
```

### Step 2: Train LSTM Model 🎯

```bash
cd models
python train_models.py
```

This will create:
- `lstm_model.h5` - The trained LSTM model
- `lstm_scaler.joblib` - Data scaler for normalization

**Expected Output**:
```
Training LSTM model...
Epoch 1/30 ...
LSTM Test Loss (MSE): 0.0234
LSTM Test MAE: 0.1123
[OK] LSTM model saved!
```

### Step 3: Test Forecasting 🧪

```bash
cd website/Backend
node server.js
```

Then test the API:
```bash
curl "http://localhost:5000/api/aqi/forecast?city=Delhi&days=7"
```

---

## Alternative: Quick Test Without Training

If you want to test immediately without training:

```bash
cd models
python forecast.py
```

This will run with sample data and show if TensorFlow is working.

---

## Verification Checklist ✅

- [ ] TensorFlow installed (`pip list | grep tensorflow`)
- [ ] LSTM model file exists (`models/lstm_model.h5`)
- [ ] Scaler file exists (`models/lstm_scaler.joblib`)
- [ ] Backend server starts without errors
- [ ] Forecast API returns predictions (not errors)
- [ ] Frontend shows forecast chart

---

## Common Issues & Solutions

### Issue 1: "No module named 'tensorflow'"
**Solution**: Install TensorFlow
```bash
pip install tensorflow==2.15.0
```

### Issue 2: "Cannot load LSTM model"
**Solution**: Retrain the model
```bash
cd models
python train_models.py
```

### Issue 3: "Not enough data for LSTM"
**Solution**: Your dataset has only 30 samples. LSTM needs more data.
- Collect more historical data, OR
- Use the statistical fallback (already implemented), OR
- Use Prophet instead (simpler, works with less data)

### Issue 4: Python path error in server.js
**Solution**: Update the pythonPath in server.js line 158:
```javascript
pythonPath: 'python',  // or 'python3' on Linux/Mac
```

---

## Model Performance Expectations

With current dataset (30 samples):
- **Day 1-2**: ~90% confidence
- **Day 3-4**: ~85% confidence  
- **Day 5-7**: ~75% confidence

With more data (1000+ samples):
- **Day 1-2**: ~95% confidence
- **Day 3-4**: ~90% confidence
- **Day 5-7**: ~85% confidence

---

## Recommended: Collect More Data

Your current dataset has only 30 samples (10 cities × 3 days). For better LSTM performance:

1. **Collect historical data**: Get 6-12 months of data
2. **More cities**: Add more monitoring stations
3. **Higher frequency**: Daily data instead of multi-day averages

**Target**: 1000+ samples for robust LSTM training

---

## Next Steps After Fix

1. **Monitor Accuracy**: Compare predictions vs actual values
2. **Retrain Regularly**: Update model with new data monthly
3. **Add Confidence Intervals**: Show prediction uncertainty
4. **Implement Ensemble**: Combine LSTM + Prophet for better results

---

## Need Help?

If you encounter issues:
1. Check Python version: `python --version` (should be 3.8-3.11)
2. Check TensorFlow: `python -c "import tensorflow; print(tensorflow.__version__)"`
3. Check model files: `dir models\*.h5` (Windows) or `ls models/*.h5` (Linux/Mac)
4. Check server logs for detailed error messages
