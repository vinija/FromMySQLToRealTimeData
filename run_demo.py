#!/usr/bin/env python3
"""
MySQL Scaling Demo Runner
Quick script to run the Streamlit demo app
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run the Streamlit demo app"""
    project_root = Path(__file__).parent
    
    print("🚀 Starting MySQL Scaling Demo App...")
    print("=" * 50)
    
    # Check if streamlit is installed
    try:
        import streamlit
        print("✅ Streamlit is installed")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'streamlit'], check=True)
        print("✅ Streamlit installed")
    
    # Check if plotly is installed
    try:
        import plotly
        print("✅ Plotly is installed")
    except ImportError:
        print("❌ Plotly not found. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'plotly'], check=True)
        print("✅ Plotly installed")
    
    # Run the Streamlit app
    print("\n🌐 Starting Streamlit app...")
    print("The app will open in your browser at http://localhost:8501")
    print("Press Ctrl+C to stop the app")
    print("=" * 50)
    
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 
            str(project_root / 'streamlit_app.py'),
            '--server.port', '8501',
            '--server.address', 'localhost'
        ], cwd=project_root)
    except KeyboardInterrupt:
        print("\n👋 Demo app stopped. Thanks for using MySQL Scaling Demo!")
    except Exception as e:
        print(f"❌ Error running demo app: {e}")

if __name__ == "__main__":
    main()
