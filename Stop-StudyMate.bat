@echo off
title Stop StudyMate AI
echo ====================================================
echo           Stopping StudyMate AI Services
echo ====================================================
echo.

echo Stopping Backend on Port 5000...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo Stopping Frontend on Port 5173...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5173" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo All StudyMate AI background services have been stopped.
echo ====================================================
pause
