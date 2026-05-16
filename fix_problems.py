# UPI Fraud Detection System - Complete Fix Guide
# Run this script to fix all common issues

import os
import sys
import subprocess
import shutil

def check_files():
    """Check if all required files exist"""
    required_files = [
        'app.py',
        'model.pkl',
        'templates/index.html',
        'templates/records.html',
        'static/style.css',
        'fraud_detection.db'
    ]

    print("📁 Checking required files...")
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            missing.append(file)

    return len(missing) == 0

def regenerate_model():
    """Regenerate the ML model if needed"""
    print("\n🤖 Checking ML model...")
    if os.path.exists('model.pkl'):
        print("✅ Model file exists")
        return True

    print("❌ Model file missing - regenerating...")
    try:
        # Run the simple training script
        result = subprocess.run([sys.executable, 'simple_training.py'],
                              capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("✅ Model regenerated successfully")
            return True
        else:
            print(f"❌ Model regeneration failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error regenerating model: {e}")
        return False

def fix_database():
    """Ensure database is properly initialized"""
    print("\n🗄️ Checking database...")
    if not os.path.exists('fraud_detection.db'):
        print("❌ Database missing - creating...")
        # The app will create it when it runs
        return True

    print("✅ Database exists")
    return True

def create_startup_script():
    """Create an easy startup script"""
    startup_script = '''@echo off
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
'''

    with open('START_HERE.bat', 'w') as f:
        f.write(startup_script)

    print("✅ Created START_HERE.bat for easy startup")

def main():
    print("🔧 UPI Fraud Detection System - Problem Fixer")
    print("=" * 50)

    # Change to project directory
    project_dir = r"c:\Users\Lenovo\Desktop\project minor"
    os.chdir(project_dir)
    print(f"📂 Working in: {os.getcwd()}")

    # Check files
    files_ok = check_files()

    # Fix model
    model_ok = regenerate_model()

    # Check database
    db_ok = fix_database()

    # Create startup script
    create_startup_script()

    print("\n" + "=" * 50)
    print("📋 FIX SUMMARY:")

    if files_ok and model_ok and db_ok:
        print("✅ All systems ready!")
        print("\n🚀 TO START THE APPLICATION:")
        print("1. Double-click: START_HERE.bat")
        print("2. Or run: python app.py")
        print("3. Open browser: http://localhost:5000")
        print("\n📊 Analytics: http://localhost:5000/records")
    else:
        print("❌ Some issues remain. Please check the errors above.")

    print("\n🔍 TROUBLESHOOTING:")
    print("- If Python not found: Install Python 3.8+ from python.org")
    print("- If imports fail: Run: pip install flask opencv-python numpy scikit-learn pillow")
    print("- If port 5000 busy: Change port in app.py (app.run(port=5001))")
    print("- If browser shows error: Wait 5 seconds after starting")

if __name__ == "__main__":
    main()