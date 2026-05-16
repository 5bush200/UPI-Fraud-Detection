np@echo off
echo ========================================
echo   UPI Fraud Detection System
echo ========================================
echo.
echo Starting Flask application...
echo.
cd /d "%~dp0"
python app.py
echo.
echo If the app doesn't start, try:
echo python start_app.py
echo.
pause
