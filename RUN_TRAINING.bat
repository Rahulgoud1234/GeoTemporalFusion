@echo off
REM This script runs the 50-epoch training with proper Python environment
REM It ensures the venv Python is used (not system Python)

echo.
echo ============================================================================
echo   WILDFIRE AI MODEL - 50 EPOCH TRAINING
echo ============================================================================
echo.

set PYTHON_EXE=C:\Users\Dell\OneDrive\Desktop\rama krishna-mroads\GeoTemporalFusion\venv\Scripts\python.exe
set SCRIPT_DIR=C:\Users\Dell\OneDrive\Desktop\rama krishna-mroads\GeoTemporalFusion

echo [IMPORTANT] Using Python from venv (not system Python)
echo Path: %PYTHON_EXE%
echo.

echo [STATUS] Starting training with 50 epochs...
echo [STATUS] Expected duration: ~1.5-2 hours on CPU
echo [STATUS] You will see: "EPOCH X/50 DONE" for each completed epoch
echo.

cd /d "%SCRIPT_DIR%"
"%PYTHON_EXE%" step5_train.py

echo.
echo ============================================================================
echo   TRAINING COMPLETE - Check terminal above for results
echo ============================================================================
pause
