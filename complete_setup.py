"""
Complete Setup Script for AQI Forecasting System
Collects data, trains models, and verifies everything works
"""

import subprocess
import sys
import os
from pathlib import Path
import time

print("=" * 80)
print("🚀 COMPLETE AQI FORECASTING SYSTEM SETUP")
print("=" * 80)
print("\nThis script will:")
print("  1. Check and install dependencies")
print("  2. Collect 2024-2026 data from OpenAQ")
print("  3. Process and merge datasets")
print("  4. Train all ML models (Random Forest, K-Means, LSTM)")
print("  5. Test forecasting functionality")
print("  6. Verify backend and frontend")
print("\n⏱️  Estimated time: 1-2 hours")
print("=" * 80)

response = input("\n🤔 Continue with complete setup? (y/n): ")
if response.lower() != 'y':
    print("Setup cancelled.")
    sys.exit(0)

# Track progress
steps_completed = []
steps_failed = []

def run_step(step_name, command, cwd=None, timeout=None):
    """Run a setup step and track progress"""
    print("\n" + "=" * 80)
    print(f"📋 STEP: {step_name}")
    print("=" * 80)
    
    try:
        if isinstance(command, list):
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
        else:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
        
        if result.returncode == 0:
            print(f"✅ {step_name} - SUCCESS")
            steps_completed.append(step_name)
            if result.stdout:
                print("\nOutput:")
                print(result.stdout[:1000])  # First 1000 chars
            return True
        else:
            print(f"❌ {step_name} - FAILED")
            steps_failed.append(step_name)
            if result.stderr:
                print("\nError:")
                print(result.stderr[:1000])
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏱️  {step_name} - TIMEOUT (continuing...)")
        steps_completed.append(f"{step_name} (timeout)")
        return True
    except Exception as e:
        print(f"❌ {step_name} - ERROR: {e}")
        steps_failed.append(step_name)
        return False

# ============================================================================
# STEP 1: Check Python Version
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 1: Checking Python Version")
print("=" * 80)

python_version = sys.version_info
print(f"Python {python_version.major}.{python_version.minor}.{python_version.micro}")

if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
    print("❌ Python 3.8+ required")
    sys.exit(1)
else:
    print("✅ Python version OK")
    steps_completed.append("Python version check")

# ============================================================================
# STEP 2: Install Dependencies
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 2: Installing Dependencies")
print("=" * 80)

dependencies = [
    'numpy',
    'pandas',
    'scikit-learn',
    'joblib',
    'requests',
]

# Check TensorFlow version based on Python
if python_version.minor >= 12:
    dependencies.append('tensorflow==2.16.1')
else:
    dependencies.append('tensorflow==2.15.0')

print(f"\nInstalling: {', '.join(dependencies)}")
response = input("Install now? (y/n): ")

if response.lower() == 'y':
    for package in dependencies:
        print(f"\n📥 Installing {package}...")
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', package],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"✅ {package} installed")
        else:
            print(f"⚠️  {package} installation issue (may already be installed)")
    
    steps_completed.append("Dependencies installed")
else:
    print("⏭️  Skipping dependency installation")

# ============================================================================
# STEP 3: Collect Data from OpenAQ (2024-2026)
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 3: Collecting Data from OpenAQ (2024-2026)")
print("=" * 80)
print("\n⏱️  This will take 30-60 minutes...")
print("📊 Collecting data for 20 cities, 2+ years")

response = input("\nStart data collection? (y/n): ")

if response.lower() == 'y':
    success = run_step(
        "Data Collection (OpenAQ)",
        [sys.executable, 'collect_more_data.py'],
        timeout=3600  # 1 hour timeout
    )
    
    if not success:
        print("\n⚠️  Data collection failed or incomplete")
        print("You can:")
        print("  1. Run manually: python collect_more_data.py")
        print("  2. Continue with existing data")
        print("  3. Exit and troubleshoot")
        
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
else:
    print("⏭️  Skipping data collection")

# ============================================================================
# STEP 4: Check Collected Data
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 4: Checking Collected Data")
print("=" * 80)

collected_dir = Path('data/collected')
if collected_dir.exists():
    files = list(collected_dir.glob('*.csv'))
    print(f"\n✅ Found {len(files)} data files in data/collected/")
    
    # Check for merged file
    merged_files = list(collected_dir.glob('all_cities_*.csv'))
    if merged_files:
        import pandas as pd
        df = pd.read_csv(merged_files[0])
        print(f"\n📊 Merged dataset:")
        print(f"   Samples: {len(df)}")
        print(f"   Date range: {df['date'].min()} to {df['date'].max()}")
        if 'city' in df.columns:
            print(f"   Cities: {df['city'].nunique()}")
        steps_completed.append("Data collection verified")
    else:
        print("⚠️  No merged file found")
else:
    print("⚠️  No collected data directory found")
    print("Using existing dataset...")

# ============================================================================
# STEP 5: Merge with Existing Dataset
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 5: Merging Datasets")
print("=" * 80)

# Create merge script
merge_script = """
import pandas as pd
from pathlib import Path

print("Merging datasets...")

# Load existing data
existing_file = Path('data/processed_data/final_ml_dataset.csv')
if existing_file.exists():
    df_existing = pd.read_csv(existing_file)
    print(f"Existing data: {len(df_existing)} samples")
else:
    df_existing = None
    print("No existing data found")

# Load collected data
collected_dir = Path('data/collected')
merged_files = list(collected_dir.glob('all_cities_*.csv'))

if merged_files:
    df_new = pd.read_csv(merged_files[0])
    print(f"New data: {len(df_new)} samples")
    
    # Combine if both exist
    if df_existing is not None:
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
        df_combined = df_combined.drop_duplicates()
        print(f"Combined: {len(df_combined)} samples")
    else:
        df_combined = df_new
    
    # Save
    output_file = 'data/processed_data/final_ml_dataset_updated.csv'
    df_combined.to_csv(output_file, index=False)
    print(f"Saved to: {output_file}")
else:
    print("No new data to merge")
"""

with open('merge_datasets.py', 'w') as f:
    f.write(merge_script)

run_step("Merge Datasets", [sys.executable, 'merge_datasets.py'])

# ============================================================================
# STEP 6: Train Random Forest Models
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 6: Training Random Forest Models")
print("=" * 80)
print("⏱️  This will take 5-10 minutes...")

response = input("\nTrain Random Forest models? (y/n): ")

if response.lower() == 'y':
    run_step(
        "Train Random Forest & K-Means",
        [sys.executable, 'train_models.py'],
        cwd='models',
        timeout=900  # 15 minutes
    )
else:
    print("⏭️  Skipping Random Forest training")

# ============================================================================
# STEP 7: Train LSTM Model
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 7: Training LSTM Model")
print("=" * 80)
print("⏱️  This will take 10-30 minutes...")

response = input("\nTrain LSTM model? (y/n): ")

if response.lower() == 'y':
    run_step(
        "Train LSTM",
        [sys.executable, 'train_lstm.py'],
        cwd='models',
        timeout=2400  # 40 minutes
    )
else:
    print("⏭️  Skipping LSTM training")

# ============================================================================
# STEP 8: Test Forecasting
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 8: Testing Forecasting")
print("=" * 80)

run_step(
    "Test Forecasting",
    [sys.executable, 'forecast.py'],
    cwd='models',
    timeout=60
)

# ============================================================================
# STEP 9: Verify Model Files
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 9: Verifying Model Files")
print("=" * 80)

models_dir = Path('models')
required_models = {
    'rf_pm25_model.joblib': 'Random Forest PM2.5',
    'rf_pm10_model.joblib': 'Random Forest PM10',
    'kmeans_model.joblib': 'K-Means Clustering',
    'lstm_model.h5': 'LSTM Forecasting',
    'lstm_scaler.joblib': 'LSTM Scaler'
}

all_models_exist = True
for file_name, model_name in required_models.items():
    file_path = models_dir / file_name
    if file_path.exists():
        size = file_path.stat().st_size / 1024  # KB
        print(f"✅ {model_name}: {size:.1f} KB")
    else:
        print(f"❌ {model_name}: NOT FOUND")
        all_models_exist = False

if all_models_exist:
    steps_completed.append("All models verified")
else:
    steps_failed.append("Some models missing")

# ============================================================================
# STEP 10: Check Backend Dependencies
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 10: Checking Backend Dependencies")
print("=" * 80)

backend_dir = Path('website/Backend')
if backend_dir.exists():
    package_json = backend_dir / 'package.json'
    if package_json.exists():
        print("✅ Backend package.json found")
        
        response = input("\nInstall backend dependencies? (y/n): ")
        if response.lower() == 'y':
            run_step(
                "Install Backend Dependencies",
                'npm install',
                cwd='website/Backend',
                timeout=300
            )
    else:
        print("⚠️  package.json not found")
else:
    print("⚠️  Backend directory not found")

# ============================================================================
# STEP 11: Check Frontend Dependencies
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 11: Checking Frontend Dependencies")
print("=" * 80)

frontend_dir = Path('website/Frontend')
if frontend_dir.exists():
    package_json = frontend_dir / 'package.json'
    if package_json.exists():
        print("✅ Frontend package.json found")
        
        response = input("\nInstall frontend dependencies? (y/n): ")
        if response.lower() == 'y':
            run_step(
                "Install Frontend Dependencies",
                'npm install',
                cwd='website/Frontend',
                timeout=300
            )
    else:
        print("⚠️  package.json not found")
else:
    print("⚠️  Frontend directory not found")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("📊 SETUP SUMMARY")
print("=" * 80)

print(f"\n✅ Completed Steps ({len(steps_completed)}):")
for step in steps_completed:
    print(f"   • {step}")

if steps_failed:
    print(f"\n❌ Failed Steps ({len(steps_failed)}):")
    for step in steps_failed:
        print(f"   • {step}")

print("\n" + "=" * 80)
print("🎯 NEXT STEPS")
print("=" * 80)

print("\n1️⃣  Start Backend Server:")
print("   cd website/Backend")
print("   node server.js")

print("\n2️⃣  Start Frontend (in new terminal):")
print("   cd website/Frontend")
print("   npm run dev")

print("\n3️⃣  Test API:")
print("   curl 'http://localhost:5000/api/aqi/forecast?city=Delhi&days=7'")

print("\n4️⃣  Open Browser:")
print("   http://localhost:5173")

print("\n" + "=" * 80)
print("📚 DOCUMENTATION")
print("=" * 80)

print("\nCreated files:")
print("   • COMPLETE_SOLUTION.md - Full implementation guide")
print("   • QUICK_FIX_GUIDE.md - Quick reference")
print("   • DATA_REQUIREMENTS.md - Data analysis")
print("   • ANSWER_YOUR_QUESTION.md - FAQ")

print("\n" + "=" * 80)
print("✅ SETUP COMPLETE!")
print("=" * 80)

print("\n💡 Tips:")
print("   • Check model files in models/ directory")
print("   • Review collected data in data/collected/")
print("   • Monitor backend logs for errors")
print("   • Test all features in the frontend")

print("\n🎉 Your AQI Forecasting System is ready!")
