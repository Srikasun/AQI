"""
Model Comparison Script
Compares different forecasting approaches for AQI prediction
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

print("=" * 70)
print("AQI Forecasting Model Comparison")
print("=" * 70)

# Load data
DATA_PATH = '../data/processed_data/final_ml_dataset.csv'
df = pd.read_csv(DATA_PATH)
df['From Date'] = pd.to_datetime(df['From Date'])
df = df.sort_values('From Date')

pollutants = ['PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']
df_clean = df[['From Date'] + pollutants].dropna()

print(f"\n📊 Dataset: {len(df_clean)} samples")
print(f"   Date range: {df_clean['From Date'].min()} to {df_clean['From Date'].max()}")
print(f"   Pollutants: {pollutants}")

# Split data for testing
train_size = int(0.8 * len(df_clean))
train_data = df_clean[:train_size]
test_data = df_clean[train_size:]

print(f"\n📊 Split: {len(train_data)} train, {len(test_data)} test")

results = {}

# ============================================================================
# Model 1: LSTM (Deep Learning)
# ============================================================================
print("\n" + "=" * 70)
print("Model 1: LSTM (Long Short-Term Memory)")
print("=" * 70)

try:
    from tensorflow import keras
    import joblib
    
    model = keras.models.load_model('lstm_model.h5')
    scaler = joblib.load('lstm_scaler.joblib')
    
    # Prepare test sequences
    sequence_length = 7
    data_scaled = scaler.transform(df_clean[pollutants].values)
    
    X_test = []
    y_test = []
    for i in range(train_size, len(data_scaled) - sequence_length):
        X_test.append(data_scaled[i:i+sequence_length])
        y_test.append(data_scaled[i+sequence_length])
    
    X_test = np.array(X_test)
    y_test = np.array(y_test)
    
    if len(X_test) > 0:
        predictions = model.predict(X_test, verbose=0)
        predictions_original = scaler.inverse_transform(predictions)
        y_test_original = scaler.inverse_transform(y_test)
        
        mae = np.mean(np.abs(predictions_original - y_test_original))
        rmse = np.sqrt(np.mean((predictions_original - y_test_original)**2))
        
        results['LSTM'] = {
            'status': 'Available',
            'mae': float(mae),
            'rmse': float(rmse),
            'pros': [
                'Captures temporal dependencies',
                'Learns complex patterns',
                'Good for sequential data',
                'Handles non-linear relationships'
            ],
            'cons': [
                'Requires more training data',
                'Longer training time',
                'Needs TensorFlow (large dependency)',
                'Can overfit with small datasets'
            ],
            'best_for': '1-3 day forecasts with sufficient data (1000+ samples)'
        }
        
        print(f"✅ LSTM Model Loaded")
        print(f"   MAE: {mae:.2f}")
        print(f"   RMSE: {rmse:.2f}")
        print(f"   Test samples: {len(X_test)}")
    else:
        print("⚠️  Not enough test data for LSTM evaluation")
        results['LSTM'] = {'status': 'Insufficient test data'}
        
except Exception as e:
    print(f"❌ LSTM not available: {e}")
    results['LSTM'] = {
        'status': 'Not Available',
        'error': str(e),
        'solution': 'Run: python train_lstm.py'
    }

# ============================================================================
# Model 2: Prophet (Facebook)
# ============================================================================
print("\n" + "=" * 70)
print("Model 2: Prophet (Facebook Time Series)")
print("=" * 70)

try:
    from prophet import Prophet
    
    # Prepare data for Prophet
    prophet_df = df_clean[['From Date', 'PM2_5']].copy()
    prophet_df.columns = ['ds', 'y']
    prophet_train = prophet_df[:train_size]
    prophet_test = prophet_df[train_size:]
    
    # Train Prophet
    model_prophet = Prophet(
        daily_seasonality=True,
        weekly_seasonality=True,
        yearly_seasonality=False,  # Not enough data
        changepoint_prior_scale=0.05
    )
    model_prophet.fit(prophet_train)
    
    # Make predictions
    future = model_prophet.make_future_dataframe(periods=len(prophet_test))
    forecast = model_prophet.predict(future)
    
    # Evaluate
    forecast_test = forecast.iloc[train_size:]
    mae = np.mean(np.abs(forecast_test['yhat'].values - prophet_test['y'].values))
    rmse = np.sqrt(np.mean((forecast_test['yhat'].values - prophet_test['y'].values)**2))
    
    results['Prophet'] = {
        'status': 'Available',
        'mae': float(mae),
        'rmse': float(rmse),
        'pros': [
            'Excellent for seasonal patterns',
            'Handles missing data well',
            'Easy to interpret',
            'Built-in trend detection',
            'Works with less data'
        ],
        'cons': [
            'Less flexible than LSTM',
            'Better for longer-term trends',
            'Single variable at a time',
            'May miss short-term fluctuations'
        ],
        'best_for': '4-7 day forecasts with seasonal patterns'
    }
    
    print(f"✅ Prophet Model Trained")
    print(f"   MAE: {mae:.2f}")
    print(f"   RMSE: {rmse:.2f}")
    
except Exception as e:
    print(f"❌ Prophet not available: {e}")
    results['Prophet'] = {
        'status': 'Not Available',
        'error': str(e),
        'solution': 'Run: pip install prophet'
    }

# ============================================================================
# Model 3: XGBoost with Lag Features
# ============================================================================
print("\n" + "=" * 70)
print("Model 3: XGBoost with Lag Features")
print("=" * 70)

try:
    from xgboost import XGBRegressor
    
    # Create lag features
    def create_lag_features(df, lags=[1, 2, 3, 7]):
        df_lag = df.copy()
        for lag in lags:
            for col in pollutants:
                df_lag[f'{col}_lag{lag}'] = df_lag[col].shift(lag)
        return df_lag.dropna()
    
    df_lag = create_lag_features(df_clean[pollutants])
    
    # Split
    X = df_lag.drop(columns=pollutants)
    y = df_lag['PM2_5']
    
    split_idx = int(0.8 * len(X))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # Train
    model_xgb = XGBRegressor(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    )
    model_xgb.fit(X_train, y_train)
    
    # Predict
    predictions = model_xgb.predict(X_test)
    mae = np.mean(np.abs(predictions - y_test))
    rmse = np.sqrt(np.mean((predictions - y_test)**2))
    
    results['XGBoost'] = {
        'status': 'Available',
        'mae': float(mae),
        'rmse': float(rmse),
        'pros': [
            'Fast training and prediction',
            'No deep learning required',
            'Good performance',
            'Handles missing data',
            'Feature importance available'
        ],
        'cons': [
            'Needs manual feature engineering',
            'Less natural for sequences',
            'May not capture long-term dependencies',
            'Requires lag feature creation'
        ],
        'best_for': 'Fast predictions with engineered features'
    }
    
    print(f"✅ XGBoost Model Trained")
    print(f"   MAE: {mae:.2f}")
    print(f"   RMSE: {rmse:.2f}")
    
except Exception as e:
    print(f"❌ XGBoost not available: {e}")
    results['XGBoost'] = {
        'status': 'Not Available',
        'error': str(e),
        'solution': 'Run: pip install xgboost'
    }

# ============================================================================
# Model 4: Simple Statistical (Baseline)
# ============================================================================
print("\n" + "=" * 70)
print("Model 4: Statistical Baseline (Moving Average)")
print("=" * 70)

# Simple moving average
window = 7
predictions_stat = []
actuals_stat = []

for i in range(train_size + window, len(df_clean)):
    recent_values = df_clean['PM2_5'].iloc[i-window:i].values
    prediction = np.mean(recent_values)
    actual = df_clean['PM2_5'].iloc[i]
    predictions_stat.append(prediction)
    actuals_stat.append(actual)

mae_stat = np.mean(np.abs(np.array(predictions_stat) - np.array(actuals_stat)))
rmse_stat = np.sqrt(np.mean((np.array(predictions_stat) - np.array(actuals_stat))**2))

results['Statistical'] = {
    'status': 'Available',
    'mae': float(mae_stat),
    'rmse': float(rmse_stat),
    'pros': [
        'Very simple and fast',
        'No training required',
        'Always available',
        'Good baseline for comparison'
    ],
    'cons': [
        'Cannot capture complex patterns',
        'No trend detection',
        'Poor for long-term forecasts',
        'Ignores external factors'
    ],
    'best_for': 'Baseline comparison and fallback'
}

print(f"✅ Statistical Model")
print(f"   MAE: {mae_stat:.2f}")
print(f"   RMSE: {rmse_stat:.2f}")

# ============================================================================
# Summary and Recommendations
# ============================================================================
print("\n" + "=" * 70)
print("📊 Model Comparison Summary")
print("=" * 70)

# Create comparison table
print("\n{:<15} {:<15} {:<10} {:<10}".format("Model", "Status", "MAE", "RMSE"))
print("-" * 50)

for model_name, model_info in results.items():
    status = model_info.get('status', 'Unknown')
    mae = model_info.get('mae', 'N/A')
    rmse = model_info.get('rmse', 'N/A')
    
    if isinstance(mae, float):
        mae = f"{mae:.2f}"
    if isinstance(rmse, float):
        rmse = f"{rmse:.2f}"
    
    print(f"{model_name:<15} {status:<15} {mae:<10} {rmse:<10}")

# Recommendations
print("\n" + "=" * 70)
print("💡 Recommendations")
print("=" * 70)

print("\n🎯 For Your Project (7-day forecasting):")
print("\n1. SHORT-TERM (1-3 days): LSTM ⭐⭐⭐⭐⭐")
print("   - Best accuracy for near-term predictions")
print("   - Captures recent trends and patterns")
print("   - Requires: TensorFlow, trained model")

print("\n2. LONG-TERM (4-7 days): Prophet ⭐⭐⭐⭐")
print("   - Better for seasonal trends")
print("   - More stable for distant forecasts")
print("   - Requires: prophet library")

print("\n3. HYBRID APPROACH (Recommended): ⭐⭐⭐⭐⭐")
print("   - Days 1-3: Use LSTM predictions")
print("   - Days 4-7: Use Prophet predictions")
print("   - Fallback: Statistical method if models unavailable")

print("\n4. PRODUCTION SETUP:")
print("   - Primary: LSTM (if available)")
print("   - Secondary: XGBoost (fast, reliable)")
print("   - Fallback: Statistical (always works)")

# Save results
results_path = 'model_comparison_results.json'
with open(results_path, 'w') as f:
    json.dump(results, f, indent=2)

print(f"\n✅ Results saved to: {results_path}")

print("\n" + "=" * 70)
print("🚀 Next Steps")
print("=" * 70)
print("\n1. Install missing dependencies:")
print("   pip install tensorflow prophet xgboost")
print("\n2. Train LSTM model:")
print("   python train_lstm.py")
print("\n3. Implement hybrid forecasting:")
print("   Update forecast.py to use multiple models")
print("\n4. Collect more data:")
print("   Target: 1000+ samples for robust predictions")
