#!/usr/bin/env python3
"""
Startup script for the Road Completion Dashboard
Provides a user-friendly way to launch the Flask application
"""

import os
import sys
import webbrowser
import time
from threading import Timer

def open_browser():
    """Open the default web browser to the application"""
    webbrowser.open('http://localhost:3000')

def main():
    print("🛣️ Road Completion Dashboard")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found!")
        print("Please run this script from the project directory.")
        sys.exit(1)
    
    # Check if templates directory exists
    if not os.path.exists('templates'):
        print("❌ Error: templates directory not found!")
        print("Please ensure all project files are present.")
        sys.exit(1)
    
    print("✅ Project structure verified")
    print("🚀 Starting Flask application...")
    print("📱 The application will open in your browser automatically")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 40)
    
    # Open browser after a short delay
    Timer(2.0, open_browser).start()
    
    try:
        # Import and run the Flask app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=3000)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("Please check that all dependencies are installed:")
        print("pip install -r requirements.txt")
        sys.exit(1)

if __name__ == "__main__":
    main()

