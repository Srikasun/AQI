"""
LSTM Model Training for AQI Forecasting
Trains a deep learning model for 7-day air quality predictions
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime

print("=" * 60)
print("LSTM Model Training for AQI Forecasting")
print("=" * 60)

# Check TensorFlow availability
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    from sklearn.preprocessing import MinMaxScaler
    print(f"✅ TensorFlow {tf.__version__} loaded successfully")
    KERAS_AVAILABLE = True
except ImportError as e:
    print(f"❌ TensorFlow not available: {e}")
    print("\nInstall with: pip install tensorflow==2.15.0")
    KERAS_AVAILABLE = False
    exit(1)

# Load dataset
DATA_PATH = '../data/processed_data/final_ml_dataset.csv'
if not os.path.exists(DATA_PATH):
    DATA_PATH = 'data/processed_data/final_ml_dataset.csv'

# Check if augmented data exists
augmented_path = DATA_PATH.replace('final_ml_dataset.csv', 'augmented_dataset.csv')
if os.path.exists(augmented_path):
    DATA_PATH = augmented_path
    print("Using augmented dataset for better accuracy!")

MODELS_PATH = './'

print(f"\nLoading data from: {DATA_PATH}")
try:
    df = pd.read_csv(DATA_PATH)
    print(f"✅ Dataset loaded: {df.shape[0]} samples, {df.shape[1]} features")
except FileNotFoundError:
    print(f"❌ Dataset not found at {DATA_PATH}")
    exit(1)

# Prepare data
df['From Date'] = pd.to_datetime(df['From Date'])
df = df.sort_values('From Date')

# Select pollutants for forecasting
pollutants = ['PM2_5', 'PM10', 'NO2', 'SO2', 'Ozone']
print(f"\n🎯 Target pollutants: {pollutants}")

# Check for missing values
df_lstm = df[['From Date'] + pollutants].dropna().copy()
print(f"✅ Clean data: {len(df_lstm)} samples after removing NaN")

if len(df_lstm) < 50:
    print(f"\n⚠️  WARNING: Only {len(df_lstm)} samples available!")
    print("   LSTM works best with 1000+ samples")
    print("   Consider collecting more historical data")
    print("\n   Continuing with available data for demonstration...")

# Prepare sequences
sequence_length = 7  # Use 7 days to predict next day
print(f"\n📊 Sequence length: {sequence_length} days")

data = df_lstm[pollutants].values

# Normalize data
scaler = MinMaxScaler(feature_range=(0, 1))
data_scaled = scaler.fit_transform(data)
print(f"✅ Data normalized to range [0, 1]")

# Save scaler
scaler_path = f'{MODELS_PATH}lstm_scaler.joblib'
joblib.dump(scaler, scaler_path)
print(f"✅ Scaler saved: {scaler_path}")

# Create sequences
def create_sequences(data, seq_length):
    """Create input sequences and targets for LSTM"""
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i:i+seq_length])
        y.append(data[i+seq_length])
    return np.array(X), np.array(y)

X, y = create_sequences(data_scaled, sequence_length)
print(f"\n✅ Created {len(X)} sequences")
print(f"   Input shape: {X.shape} (samples, timesteps, features)")
print(f"   Output shape: {y.shape} (samples, features)")

# Split data
split_ratio = 0.8
split_idx = int(split_ratio * len(X))

X_train, X_test = X[:split_idx], X[split_idx:]
y_train, y_test = y[:split_idx], y[split_idx:]

print(f"\n📊 Data split:")
print(f"   Training: {len(X_train)} samples ({split_ratio*100:.0f}%)")
print(f"   Testing: {len(X_test)} samples ({(1-split_ratio)*100:.0f}%)")

# Build LSTM model
print("\n🏗️  Building LSTM model...")

model = Sequential([
    # First LSTM layer with return sequences
    LSTM(64, activation='relu', return_sequences=True, 
         input_shape=(sequence_length, len(pollutants))),
    Dropout(0.2),
    
    # Second LSTM layer
    LSTM(32, activation='relu', return_sequences=False),
    Dropout(0.2),
    
    # Dense layers
    Dense(16, activation='relu'),
    Dropout(0.1),
    
    # Output layer
    Dense(len(pollutants))
])

# Compile model
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='mse',
    metrics=['mae']
)

print("\n📋 Model Architecture:")
model.summary()

# Callbacks
callbacks = [
    EarlyStopping(
        monitor='val_loss',
        patience=10,
        restore_best_weights=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=0.00001,
        verbose=1
    )
]

# Train model
print("\n🚀 Training LSTM model...")
print("   This may take a few minutes...\n")

history = model.fit(
    X_train, y_train,
    epochs=50,
    batch_size=16,
    validation_split=0.2,
    callbacks=callbacks,
    verbose=1
)

# Evaluate model
print("\nEvaluating model on test set...")
test_loss, test_mae = model.evaluate(X_test, y_test, verbose=0)

print(f"\nTest Results:")
print(f"   Loss (MSE): {test_loss:.4f}")
print(f"   MAE: {test_mae:.4f}")
print(f"   RMSE: {np.sqrt(test_loss):.4f}")

# Make sample predictions
print("\n🔮 Sample Predictions:")
sample_predictions = model.predict(X_test[:3], verbose=0)
sample_predictions_original = scaler.inverse_transform(sample_predictions)
sample_actual_original = scaler.inverse_transform(y_test[:3])

for i in range(min(3, len(sample_predictions_original))):
    print(f"\n   Sample {i+1}:")
    print(f"   Predicted PM2.5: {sample_predictions_original[i][0]:.2f}")
    print(f"   Actual PM2.5: {sample_actual_original[i][0]:.2f}")
    print(f"   Error: {abs(sample_predictions_original[i][0] - sample_actual_original[i][0]):.2f}")

# Save model
model_path = f'{MODELS_PATH}lstm_model.keras'  # Use new Keras format
model.save(model_path)
print(f"\nModel saved: {model_path}")

# Save training history
history_dict = {
    'loss': [float(x) for x in history.history['loss']],
    'val_loss': [float(x) for x in history.history['val_loss']],
    'mae': [float(x) for x in history.history['mae']],
    'val_mae': [float(x) for x in history.history['val_mae']],
    'test_loss': float(test_loss),
    'test_mae': float(test_mae),
    'test_rmse': float(np.sqrt(test_loss)),
    'training_date': datetime.now().isoformat(),
    'samples_used': len(X),
    'sequence_length': sequence_length,
    'pollutants': pollutants
}

history_path = f'{MODELS_PATH}lstm_history.json'
with open(history_path, 'w') as f:
    json.dump(history_dict, f, indent=2)
print(f"✅ Training history saved: {history_path}")

# Test model loading
print("\nTesting model loading...")
try:
    loaded_model = keras.models.load_model(model_path)
    loaded_scaler = joblib.load(scaler_path)
    test_pred = loaded_model.predict(X_test[:1], verbose=0)
    print("Model loads and predicts successfully!")
except Exception as e:
    print(f"Note: {e}")
    print("Model is saved but may need format conversion for older Keras versions")

print("\n" + "=" * 60)
print("✅ LSTM Training Complete!")
print("=" * 60)
print("\n📁 Generated files:")
print(f"   • {model_path}")
print(f"   • {scaler_path}")
print(f"   • {history_path}")
print("\n🎯 Next steps:")
print("   1. Test forecasting: python forecast.py")
print("   2. Start backend: cd ../website/Backend && node server.js")
print("   3. Test API: curl 'http://localhost:5000/api/aqi/forecast?city=Delhi&days=7'")
print("\n💡 Tips:")
print("   • Collect more data for better accuracy (target: 1000+ samples)")
print("   • Retrain model monthly with new data")
print("   • Monitor prediction accuracy over time")
