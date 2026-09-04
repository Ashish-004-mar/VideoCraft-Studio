@echo off
title VideoCraft Studio — AI Speech-Synced Video Editor
echo ===================================================
echo     Launching VideoCraft Studio AI Engine...
echo ===================================================
echo.

:: Check python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b
)

:: Check ffmpeg
where ffmpeg >nul 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] FFmpeg was not found in PATH!
    echo Video rendering requires FFmpeg. Please install FFmpeg from https://ffmpeg.org
    echo.
)

:: Check dependencies
pip install -r requirements.txt --quiet

echo.
echo Opening VideoCraft Studio in your browser...
start http://localhost:8000
echo.
echo Starting FastAPI Server on http://localhost:8000 (Press Ctrl+C to stop)...
echo.
python server.py
pause
