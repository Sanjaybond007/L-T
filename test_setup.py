#!/usr/bin/env python3
"""
Test script to verify that all dependencies are properly installed
and the Flask application can start successfully.
"""

import sys
import importlib

def test_imports():
    """Test if all required packages can be imported"""
    required_packages = [
        'flask',
        'cv2',
        'numpy',
        'pandas',
        'matplotlib',
        'werkzeug',
        'PIL'
    ]
    
    print("🔍 Testing package imports...")
    failed_imports = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Please install missing packages using: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages imported successfully!")
        return True

def test_flask_app():
    """Test if Flask app can be created"""
    try:
        from app import app
        print("✅ Flask app created successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to create Flask app: {e}")
        return False

def test_opencv():
    """Test OpenCV functionality"""
    try:
        import cv2
        print(f"✅ OpenCV version: {cv2.__version__}")
        return True
    except Exception as e:
        print(f"❌ OpenCV test failed: {e}")
        return False

def main():
    print("🚀 Road Completion Dashboard - Setup Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if imports_ok:
        # Test Flask app
        flask_ok = test_flask_app()
        
        # Test OpenCV
        opencv_ok = test_opencv()
        
        if flask_ok and opencv_ok:
            print("\n🎉 All tests passed! You're ready to run the application.")
            print("\nTo start the application, run:")
            print("python app.py")
            print("\nThen open your browser to: http://localhost:3000")
        else:
            print("\n❌ Some tests failed. Please check the errors above.")
            sys.exit(1)
    else:
        print("\n❌ Import tests failed. Please install missing dependencies.")
        sys.exit(1)

if __name__ == "__main__":
    main()

