@echo off
title StudyMate AI Desktop Launcher
echo ====================================================
echo           Starting StudyMate AI Application
echo ====================================================
echo.

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

:: Check if port 5000 (Backend) is already in use
netstat -ano | findstr :5000 >nul 2>&1
if %errorlevel% neq 0 (
    echo [1/3] Starting Python Flask Backend...
    start /b "" "%SCRIPT_DIR%backend\venv\Scripts\python.exe" "%SCRIPT_DIR%backend\app.py"
) else (
    echo [1/3] Backend is already running on port 5000.
)

:: Check if port 5173 (Frontend) is already in use
netstat -ano | findstr :5173 >nul 2>&1
if %errorlevel% neq 0 (
    echo [2/3] Starting React Vite Frontend...
    cd /d "%SCRIPT_DIR%frontend"
    start /b "" cmd /c "npm run dev"
    cd /d "%SCRIPT_DIR%"
) else (
    echo [2/3] Frontend is already running on port 5173.
)

echo [3/3] Waiting for servers to initialize...
timeout /t 3 /nobreak >nul

echo Launching StudyMate AI in Desktop App Window...

:: Launch in Edge App Mode (Standalone borderless window)
if exist "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" (
    start "" "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --app="http://localhost:5173" --window-size=1280,850
) else if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --app="http://localhost:5173" --window-size=1280,850
) else (
    start http://localhost:5173
)

echo.
echo StudyMate AI is running! (You can minimize this window)
echo To stop StudyMate AI later, run Stop-StudyMate.bat
echo ====================================================
exit
