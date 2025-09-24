#!/usr/bin/env python3
"""
Launch script for MySQL Scaling Demo
"""
import subprocess
import sys
import time
import os

def main():
    print("🚀 Starting MySQL Scaling Demo...")
    print("=" * 50)
    
    # Change to the correct directory
    os.chdir('/Users/vinija/Desktop/SSWebinar')
    
    # Check if streamlit is available
    try:
        import streamlit
        print(f"✅ Streamlit {streamlit.__version__} is installed")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'streamlit'], check=True)
        print("✅ Streamlit installed")
    
    # Check if the demo file exists
    if not os.path.exists('streamlit_demo_simple.py'):
        print("❌ streamlit_demo_simple.py not found!")
        return
    
    print("✅ Demo file found")
    print("🌐 Starting Streamlit server...")
    print("📍 The app will be available at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the demo")
    print("=" * 50)
    
    # Start Streamlit
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 
            'streamlit_demo_simple.py',
            '--server.port', '8501',
            '--server.address', 'localhost',
            '--server.headless', 'true'
        ])
    except KeyboardInterrupt:
        print("\n👋 Demo stopped. Thanks for using MySQL Scaling Demo!")
    except Exception as e:
        print(f"❌ Error starting demo: {e}")

if __name__ == "__main__":
    main()
