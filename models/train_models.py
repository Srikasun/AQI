import pandas as pd
import numpy as np
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import json
from datetime import datetime, timedelta

try:
    from tensorflow import keras
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.callbacks import EarlyStopping
    KERAS_AVAILABLE = True
except ImportError:
    print("Warning: TensorFlow/Keras not available. LSTM model will not be trained.")
    KERAS_AVAILABLE = False

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    print("Warning: Prophet not available. Seasonal trend model will not be trained.")
    PROPHET_AVAILABLE = False

print("=" * 60)
print("Air Quality Prediction - ML Model Training")
print("=" * 60)

DATA_PATH = 'data/processed_data/final_ml_dataset.csv'
# Check if augmented data exists
import os
augmented_path = 'data/processed_data/augmented_dataset.csv'
if os.path.exists(augmented_path):
    DATA_PATH = augmented_path
    print("Using augmented dataset for better accuracy!")
elif not os.path.exists(DATA_PATH):
    DATA_PATH = '../data/processed_data/final_ml_dataset.csv'
    if os.path.exists('../data/processed_data/augmented_dataset.csv'):
        DATA_PATH = '../data/processed_data/augmented_dataset.csv'
        print("Using augmented dataset for better accuracy!")

MODELS_PATH = './'

print(f"\nLoading data from: {DATA_PATH}")
df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

df['From Date'] = pd.to_datetime(df['From Date'])
df['To Date'] = pd.to_datetime(df['To Date'])

print("\n" + "=" * 60)
print("1. Training Random Forest Models (PM2.5 and PM10)")
print("=" * 60)

features_rf = ['AOD', 'RH', 'WS', 'T_MERRA', 'RH_MERRA', 'WS_MERRA', 'BP', 'Month', 'Weekday']

available_features = [f for f in features_rf if f in df.columns]
print(f"Using features: {available_features}")

df_clean = df[available_features + ['PM2_5', 'PM10']].dropna()

X = df_clean[available_features]
y_pm25 = df_clean['PM2_5']
y_pm10 = df_clean['PM10']

X_train, X_test, y_pm25_train, y_pm25_test = train_test_split(X, y_pm25, test_size=0.2, random_state=42)
_, _, y_pm10_train, y_pm10_test = train_test_split(X, y_pm10, test_size=0.2, random_state=42)

print("\nTraining Random Forest for PM2.5...")
rf_pm25 = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf_pm25.fit(X_train, y_pm25_train)

y_pm25_pred = rf_pm25.predict(X_test)
rmse_pm25 = np.sqrt(mean_squared_error(y_pm25_test, y_pm25_pred))
r2_pm25 = r2_score(y_pm25_test, y_pm25_pred)
mae_pm25 = mean_absolute_error(y_pm25_test, y_pm25_pred)

print(f"  PM2.5 RMSE: {rmse_pm25:.2f}")
print(f"  PM2.5 R² Score: {r2_pm25:.4f}")
print(f"  PM2.5 MAE: {mae_pm25:.2f}")

print("\nTraining Random Forest for PM10...")
rf_pm10 = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf_pm10.fit(X_train, y_pm10_train)

y_pm10_pred = rf_pm10.predict(X_test)
rmse_pm10 = np.sqrt(mean_squared_error(y_pm10_test, y_pm10_pred))
r2_pm10 = r2_score(y_pm10_test, y_pm10_pred)
mae_pm10 = mean_absolute_error(y_pm10_test, y_pm10_pred)

print(f"  PM10 RMSE: {rmse_pm10:.2f}")
print(f"  PM10 R² Score: {r2_pm10:.4f}")
print(f"  PM10 MAE: {mae_pm10:.2f}")

joblib.dump(rf_pm25, f'{MODELS_PATH}rf_pm25_model.joblib')
joblib.dump(rf_pm10, f'{MODELS_PATH}rf_pm10_model.joblib')
print("\n[OK] Random Forest models saved!")

print("\n" + "=" * 60)
print("2. Training LSTM Model for Time-Series Forecasting")
print("=" * 60)

if KERAS_AVAILABLE:
    df_lstm = df[['From Date', 'PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']].dropna().copy()
    df_lstm = df_lstm.sort_values('From Date')
    
    sequence_length = 7
    
    pollutants = ['PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']
    data = df_lstm[pollutants].values
    
    from sklearn.preprocessing import MinMaxScaler
    scaler = MinMaxScaler()
    data_scaled = scaler.fit_transform(data)
    
    joblib.dump(scaler, f'{MODELS_PATH}lstm_scaler.joblib')
    
    def create_sequences(data, seq_length):
        X, y = [], []
        for i in range(len(data) - seq_length):
            X.append(data[i:i+seq_length])
            y.append(data[i+seq_length])
        return np.array(X), np.array(y)
    
    X_lstm, y_lstm = create_sequences(data_scaled, sequence_length)
    
    split_idx = int(0.8 * len(X_lstm))
    X_lstm_train, X_lstm_test = X_lstm[:split_idx], X_lstm[split_idx:]
    y_lstm_train, y_lstm_test = y_lstm[:split_idx], y_lstm[split_idx:]
    
    print(f"LSTM Training data shape: {X_lstm_train.shape}")
    print(f"LSTM Test data shape: {X_lstm_test.shape}")
    
    print("\nBuilding LSTM model...")
    model = Sequential([
        LSTM(50, activation='relu', return_sequences=True, input_shape=(sequence_length, len(pollutants))),
        Dropout(0.2),
        LSTM(50, activation='relu'),
        Dropout(0.2),
        Dense(len(pollutants))
    ])
    
    model.compile(optimizer='adam', loss='mse', metrics=['mae'])
    
    print("\nTraining LSTM model...")
    early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
    
    history = model.fit(
        X_lstm_train, y_lstm_train,
        epochs=30,
        batch_size=32,
        validation_split=0.2,
        callbacks=[early_stop],
        verbose=1
    )
    
    test_loss, test_mae = model.evaluate(X_lstm_test, y_lstm_test, verbose=0)
    print(f"\n  LSTM Test Loss (MSE): {test_loss:.4f}")
    print(f"  LSTM Test MAE: {test_mae:.4f}")
    
    model.save(f'{MODELS_PATH}lstm_model.h5')
    print("\n[OK] LSTM model saved!")
else:
    print("[WARNING] Skipping LSTM training (TensorFlow not available)")

print("\n" + "=" * 60)
print("3. Training K-Means for Pollution Source Clustering")
print("=" * 60)

cluster_features = ['PM2_5', 'PM10', 'NO2', 'SO2', 'CO', 'Ozone']
available_cluster_features = [f for f in cluster_features if f in df.columns]

df_cluster = df[available_cluster_features].dropna()

print(f"Using features for clustering: {available_cluster_features}")
print(f"Clustering {len(df_cluster)} samples...")

n_clusters = 5
kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
clusters = kmeans.fit_predict(df_cluster)

print(f"\nCluster distribution:")
unique, counts = np.unique(clusters, return_counts=True)
for cluster_id, count in zip(unique, counts):
    center = kmeans.cluster_centers_[cluster_id]
    print(f"  Cluster {cluster_id}: {count} samples")
    print(f"    Center PM2.5: {center[0]:.2f}, PM10: {center[1]:.2f}")

joblib.dump(kmeans, f'{MODELS_PATH}kmeans_model.joblib')
print("\n[OK] K-Means model saved!")

print("\n" + "=" * 60)
print("4. Training Prophet for Seasonal Trend Analysis")
print("=" * 60)

if PROPHET_AVAILABLE:
    df_prophet = df[['From Date', 'PM2_5']].dropna().copy()
    df_prophet = df_prophet.rename(columns={'From Date': 'ds', 'PM2_5': 'y'})
    df_prophet = df_prophet.sort_values('ds')
    
    print(f"Training Prophet on {len(df_prophet)} samples...")
    
    prophet_model = Prophet(
        daily_seasonality=True,
        weekly_seasonality=True,
        yearly_seasonality=True,
        changepoint_prior_scale=0.05
    )
    
    prophet_model.fit(df_prophet)
    
    future = prophet_model.make_future_dataframe(periods=7)
    forecast = prophet_model.predict(future)
    
    print("\nSample forecast (next 3 days):")
    print(forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(3).to_string(index=False))
    
    import pickle
    with open(f'{MODELS_PATH}prophet_model.pkl', 'wb') as f:
        pickle.dump(prophet_model, f)
    
    print("\n[OK] Prophet model saved!")
else:
    print("[WARNING] Skipping Prophet training (Prophet not available)")

print("\n" + "=" * 60)
print("5. Model Summary")
print("=" * 60)

model_summary = {
    "training_date": datetime.now().isoformat(),
    "dataset_size": len(df),
    "models": {
        "random_forest_pm25": {
            "rmse": float(rmse_pm25),
            "r2_score": float(r2_pm25),
            "mae": float(mae_pm25),
            "features": available_features
        },
        "random_forest_pm10": {
            "rmse": float(rmse_pm10),
            "r2_score": float(r2_pm10),
            "mae": float(mae_pm10),
            "features": available_features
        },
        "kmeans": {
            "n_clusters": n_clusters,
            "features": available_cluster_features
        }
    }
}

with open(f'{MODELS_PATH}model_summary.json', 'w') as f:
    json.dump(model_summary, f, indent=2)

print("\nModel Summary:")
print(json.dumps(model_summary, indent=2))

print("\n" + "=" * 60)
print("[SUCCESS] All models trained successfully!")
print("=" * 60)
print("\nGenerated files:")
print("  - rf_pm25_model.joblib")
print("  - rf_pm10_model.joblib")
print("  - kmeans_model.joblib")
if KERAS_AVAILABLE:
    print("  - lstm_model.h5")
    print("  - lstm_scaler.joblib")
if PROPHET_AVAILABLE:
    print("  - prophet_model.pkl")
print("  - model_summary.json")
