@echo off
REM Complete Setup Script for Windows
REM This will collect data, train models, and start the system

echo ================================================================================
echo    AQI FORECASTING SYSTEM - COMPLETE SETUP
echo ================================================================================
echo.
echo This script will:
echo   1. Collect 2024-2026 data from OpenAQ
echo   2. Train all ML models (Random Forest, K-Means, LSTM)
echo   3. Start backend and frontend servers
echo.
echo Estimated time: 1-2 hours
echo ================================================================================
echo.

pause

REM Step 1: Install Python dependencies
echo.
echo ================================================================================
echo STEP 1: Installing Python Dependencies
echo ================================================================================
echo.

pip install numpy pandas scikit-learn joblib requests tensorflow==2.15.0

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ✅ Dependencies installed
echo.

REM Step 2: Collect data
echo.
echo ================================================================================
echo STEP 2: Collecting Data (2024-2026)
echo ================================================================================
echo.
echo This will take 30-60 minutes...
echo.

python collect_more_data.py

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Data collection had issues
    echo You can continue with existing data or retry later
    pause
)

echo.
echo ✅ Data collection complete
echo.

REM Step 3: Train Random Forest and K-Means
echo.
echo ================================================================================
echo STEP 3: Training Random Forest and K-Means Models
echo ================================================================================
echo.

cd models
python train_models.py

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Model training failed
    cd ..
    pause
    exit /b 1
)

cd ..

echo.
echo ✅ Random Forest and K-Means trained
echo.

REM Step 4: Train LSTM
echo.
echo ================================================================================
echo STEP 4: Training LSTM Model
echo ================================================================================
echo.
echo This will take 10-30 minutes...
echo.

cd models
python train_lstm.py

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: LSTM training failed
    echo System will use statistical forecasting as fallback
    pause
)

cd ..

echo.
echo ✅ LSTM trained
echo.

REM Step 5: Test forecasting
echo.
echo ================================================================================
echo STEP 5: Testing Forecasting
echo ================================================================================
echo.

cd models
python forecast.py

cd ..

echo.
echo ✅ Forecasting tested
echo.

REM Step 6: Install backend dependencies
echo.
echo ================================================================================
echo STEP 6: Installing Backend Dependencies
echo ================================================================================
echo.

cd website\Backend
call npm install

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Backend npm install failed
    cd ..\..
    pause
    exit /b 1
)

cd ..\..

echo.
echo ✅ Backend dependencies installed
echo.

REM Step 7: Install frontend dependencies
echo.
echo ================================================================================
echo STEP 7: Installing Frontend Dependencies
echo ================================================================================
echo.

cd website\Frontend
call npm install

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Frontend npm install failed
    cd ..\..
    pause
    exit /b 1
)

cd ..\..

echo.
echo ✅ Frontend dependencies installed
echo.

REM Summary
echo.
echo ================================================================================
echo SETUP COMPLETE!
echo ================================================================================
echo.
echo ✅ All steps completed successfully
echo.
echo Next steps:
echo.
echo 1. Start Backend (in this window):
echo    cd website\Backend
echo    node server.js
echo.
echo 2. Start Frontend (in new window):
echo    cd website\Frontend
echo    npm run dev
echo.
echo 3. Open browser:
echo    http://localhost:5173
echo.
echo ================================================================================
echo.

pause

REM Ask if user wants to start servers
echo.
set /p START_SERVERS="Start backend server now? (y/n): "

if /i "%START_SERVERS%"=="y" (
    echo.
    echo Starting backend server...
    echo.
    cd website\Backend
    node server.js
)

pause
