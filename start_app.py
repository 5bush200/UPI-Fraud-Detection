#!/usr/bin/env python
"""
Startup script for UPI Fraud Detection System
Handles environment issues and starts the Flask app
"""

import sys
import os
import subprocess

def main():
    print("🚀 Starting UPI Fraud Detection System...")
    print("=" * 50)

    # Set the working directory
    project_dir = r"c:\Users\Lenovo\Desktop\project minor"
    os.chdir(project_dir)

    print(f"Working directory: {os.getcwd()}")

    # Try different Python executables
    python_executables = [
        sys.executable,  # Current Python
        r"C:\Python314\python.exe",  # System Python
        r".\.venv\Scripts\python.exe",  # Virtual env
        "python",  # Default python command
    ]

    for python_exe in python_executables:
        try:
            print(f"\nTrying Python executable: {python_exe}")

            # Test if Python works
            result = subprocess.run([python_exe, "--version"],
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ Python {result.stdout.strip()} found")

                # Try to run the app
                print("Starting Flask application...")
                cmd = [python_exe, "app.py"]
                print(f"Command: {' '.join(cmd)}")

                # Start the process
                process = subprocess.Popen(cmd)
                print(f"✅ Flask app started with PID: {process.pid}")
                print("\n🌐 Open your browser and go to:")
                print("http://localhost:5000")
                print("\n📊 Analytics dashboard:")
                print("http://localhost:5000/records")

                # Wait for user input to stop
                input("\nPress Enter to stop the server...")
                process.terminate()
                return

        except Exception as e:
            print(f"❌ Failed with {python_exe}: {e}")
            continue

    print("\n❌ Could not start the Flask application with any Python executable.")
    print("Please check your Python installation.")

if __name__ == "__main__":
    main()