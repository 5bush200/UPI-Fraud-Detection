#!/usr/bin/env python
"""
Test script to identify issues with the UPI fraud detection system
"""

import sys
import os

def test_imports():
    """Test all required imports"""
    try:
        print("Testing imports...")
        import flask
        print("✅ Flask imported")
        import cv2
        print("✅ OpenCV imported")
        import numpy as np
        print("✅ NumPy imported")
        import sklearn
        print("✅ Scikit-learn imported")
        import PIL
        print("✅ PIL imported")
        import sqlite3
        print("✅ SQLite imported")
        import pickle
        print("✅ Pickle imported")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_model():
    """Test model loading"""
    try:
        print("\nTesting model loading...")
        import pickle
        model = pickle.load(open('model.pkl', 'rb'))
        print("✅ Model loaded successfully")
        print(f"Model type: {type(model)}")
        return True
    except Exception as e:
        print(f"❌ Model loading error: {e}")
        return False

def test_database():
    """Test database connection"""
    try:
        print("\nTesting database...")
        import sqlite3
        conn = sqlite3.connect('fraud_detection.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"✅ Database connected. Tables: {[t[0] for t in tables]}")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_templates():
    """Test template files"""
    try:
        print("\nTesting templates...")
        if os.path.exists('templates/index.html'):
            print("✅ index.html exists")
        else:
            print("❌ index.html missing")

        if os.path.exists('templates/records.html'):
            print("✅ records.html exists")
        else:
            print("❌ records.html missing")

        if os.path.exists('static/style.css'):
            print("✅ style.css exists")
        else:
            print("❌ style.css missing")
        return True
    except Exception as e:
        print(f"❌ Template test error: {e}")
        return False

def main():
    print("🔍 Diagnosing UPI Fraud Detection System Issues")
    print("=" * 50)

    all_good = True

    all_good &= test_imports()
    all_good &= test_model()
    all_good &= test_database()
    all_good &= test_templates()

    print("\n" + "=" * 50)
    if all_good:
        print("🎉 All tests passed! The system should work.")
        print("\nTo run the application:")
        print("cd 'c:\\Users\\Lenovo\\Desktop\\project minor'")
        print("python app.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")

if __name__ == "__main__":
    main()