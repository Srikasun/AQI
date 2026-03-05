@echo off
REM Push to New GitHub Repository

echo ================================================================================
echo    PUSH TO NEW GITHUB REPOSITORY
echo ================================================================================
echo.

REM Get new repository URL
set /p REPO_URL="Enter your new GitHub repository URL: "

echo.
echo ================================================================================
echo Step 1: Removing old remote
echo ================================================================================
git remote remove origin 2>nul

echo.
echo ================================================================================
echo Step 2: Adding new remote
echo ================================================================================
git remote add origin %REPO_URL%

echo.
echo ================================================================================
echo Step 3: Verifying remote
echo ================================================================================
git remote -v

echo.
echo ================================================================================
echo Step 4: Adding all files
echo ================================================================================
git add .

echo.
echo ================================================================================
echo Step 5: Committing changes
echo ================================================================================
git commit -m "Complete AQI forecasting system with all features working"

echo.
echo ================================================================================
echo Step 6: Pushing to new repository
echo ================================================================================
git branch -M main
git push -u origin main

echo.
echo ================================================================================
echo SUCCESS! Code pushed to new repository
echo ================================================================================
echo.
echo Repository URL: %REPO_URL%
echo.

pause
