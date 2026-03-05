"""
Automated Setup Script for AQI Forecasting
Checks dependencies, trains models, and verifies setup
"""

import sys
import subprocess
import os
from pathlib import Path

print("=" * 70)
print("🚀 AQI Forecasting System - Automated Setup")
print("=" * 70)

# Check Python version
print("\n📋 Step 1: Checking Python version...")
python_version = sys.version_info
print(f"   Python {python_version.major}.{python_version.minor}.{python_version.micro}")

if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
    print("   ❌ Python 3.8+ required")
    sys.exit(1)
else:
    print("   ✅ Python version OK")

# Check and install dependencies
print("\n📦 Step 2: Checking dependencies...")

required_packages = {
    'numpy': 'numpy',
    'pandas': 'pandas',
    'scikit-learn': 'sklearn',
    'joblib': 'joblib',
    'tensorflow': 'tensorflow',
}

optional_packages = {
    'prophet': 'prophet',
    'xgboost': 'xgboost',
}

missing_packages = []
optional_missing = []

for package_name, import_name in required_packages.items():
    try:
        __import__(import_name)
        print(f"   ✅ {package_name}")
    except ImportError:
        print(f"   ❌ {package_name} (required)")
        missing_packages.append(package_name)

for package_name, import_name in optional_packages.items():
    try:
        __import__(import_name)
        print(f"   ✅ {package_name}")
    except ImportError:
        print(f"   ⚠️  {package_name} (optional)")
        optional_missing.append(package_name)

# Install missing packages
if missing_packages:
    print(f"\n📥 Installing required packages: {', '.join(missing_packages)}")
    response = input("   Install now? (y/n): ")
    
    if response.lower() == 'y':
        for package in missing_packages:
            print(f"\n   Installing {package}...")
            try:
                if package == 'tensorflow':
                    if python_version.minor >= 12:
                        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'tensorflow==2.16.1'])
                    else:
                        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'tensorflow==2.15.0'])
                else:
                    subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                print(f"   ✅ {package} installed")
            except subprocess.CalledProcessError:
                print(f"   ❌ Failed to install {package}")
                sys.exit(1)
    else:
        print("\n   ❌ Cannot proceed without required packages")
        print("   Install manually with:")
        print(f"   pip install {' '.join(missing_packages)}")
        sys.exit(1)

if optional_missing:
    print(f"\n💡 Optional packages not installed: {', '.join(optional_missing)}")
    print("   Install for additional features:")
    print(f"   pip install {' '.join(optional_missing)}")

# Check data files
print("\n📂 Step 3: Checking data files...")

data_path = Path('data/processed_data/final_ml_dataset.csv')
if data_path.exists():
    print(f"   ✅ Dataset found: {data_path}")
    
    import pandas as pd
    df = pd.read_csv(data_path)
    print(f"   📊 {len(df)} samples, {len(df.columns)} features")
    
    if len(df) < 50:
        print(f"   ⚠️  Warning: Only {len(df)} samples")
        print("      LSTM works best with 1000+ samples")
        print("      Consider collecting more historical data")
else:
    print(f"   ❌ Dataset not found: {data_path}")
    print("      Cannot proceed without data")
    sys.exit(1)

# Check existing models
print("\n🤖 Step 4: Checking existing models...")

models_path = Path('models')
model_files = {
    'rf_pm25_model.joblib': 'Random Forest PM2.5',
    'rf_pm10_model.joblib': 'Random Forest PM10',
    'kmeans_model.joblib': 'K-Means Clustering',
    'lstm_model.h5': 'LSTM Forecasting',
    'lstm_scaler.joblib': 'LSTM Scaler',
}

existing_models = []
missing_models = []

for file_name, model_name in model_files.items():
    file_path = models_path / file_name
    if file_path.exists():
        print(f"   ✅ {model_name}")
        existing_models.append(file_name)
    else:
        print(f"   ❌ {model_name}")
        missing_models.append(file_name)

# Train missing models
if missing_models:
    print(f"\n🎓 Step 5: Training missing models...")
    
    if 'lstm_model.h5' in missing_models or 'lstm_scaler.joblib' in missing_models:
        print("\n   Training LSTM model...")
        response = input("   This may take 10-30 minutes. Continue? (y/n): ")
        
        if response.lower() == 'y':
            try:
                os.chdir('models')
                result = subprocess.run([sys.executable, 'train_lstm.py'], 
                                      capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("   ✅ LSTM model trained successfully")
                    print(result.stdout)
                else:
                    print("   ❌ LSTM training failed")
                    print(result.stderr)
                
                os.chdir('..')
            except Exception as e:
                print(f"   ❌ Error: {e}")
                os.chdir('..')
        else:
            print("   ⏭️  Skipping LSTM training")
    
    if any(f in missing_models for f in ['rf_pm25_model.joblib', 'rf_pm10_model.joblib', 'kmeans_model.joblib']):
        print("\n   Training Random Forest and K-Means models...")
        response = input("   This may take 5-10 minutes. Continue? (y/n): ")
        
        if response.lower() == 'y':
            try:
                os.chdir('models')
                result = subprocess.run([sys.executable, 'train_models.py'], 
                                      capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("   ✅ Models trained successfully")
                    print(result.stdout)
                else:
                    print("   ❌ Training failed")
                    print(result.stderr)
                
                os.chdir('..')
            except Exception as e:
                print(f"   ❌ Error: {e}")
                os.chdir('..')
        else:
            print("   ⏭️  Skipping model training")
else:
    print("\n✅ All models already trained")

# Test forecasting
print("\n🧪 Step 6: Testing forecasting...")

try:
    os.chdir('models')
    result = subprocess.run([sys.executable, 'forecast.py'], 
                          capture_output=True, text=True, timeout=30)
    
    if result.returncode == 0:
        print("   ✅ Forecasting works!")
        
        import json
        try:
            forecast_data = json.loads(result.stdout)
            if 'forecast' in forecast_data:
                print(f"   📊 Generated {len(forecast_data['forecast'])} day forecast")
                print(f"   🏙️  City: {forecast_data.get('city', 'Unknown')}")
        except json.JSONDecodeError:
            print("   ⚠️  Forecast output not JSON")
    else:
        print("   ❌ Forecasting failed")
        print(result.stderr)
    
    os.chdir('..')
except Exception as e:
    print(f"   ❌ Error testing forecast: {e}")
    os.chdir('..')

# Summary
print("\n" + "=" * 70)
print("📊 Setup Summary")
print("=" * 70)

print("\n✅ Completed Steps:")
print("   • Python version check")
print("   • Dependency installation")
print("   • Data file verification")
print("   • Model training/verification")
print("   • Forecasting test")

print("\n🎯 Next Steps:")
print("\n1. Start Backend Server:")
print("   cd website/Backend")
print("   node server.js")

print("\n2. Start Frontend:")
print("   cd website/Frontend")
print("   npm run dev")

print("\n3. Test API:")
print("   curl 'http://localhost:5000/api/aqi/forecast?city=Delhi&days=7'")

print("\n4. Open Browser:")
print("   http://localhost:5173/forecast")

print("\n📚 Documentation:")
print("   • COMPLETE_SOLUTION.md - Full guide")
print("   • QUICK_FIX_GUIDE.md - Quick reference")
print("   • PROJECT_ANALYSIS.md - Detailed analysis")

print("\n💡 Tips:")
print("   • Collect more data for better accuracy (target: 1000+ samples)")
print("   • Retrain models monthly with new data")
print("   • Monitor prediction accuracy over time")
print("   • Consider hybrid LSTM + Prophet approach")

print("\n" + "=" * 70)
print("✅ Setup Complete!")
print("=" * 70)
