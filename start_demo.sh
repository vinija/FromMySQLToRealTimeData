#!/bin/bash
cd /Users/vinija/Desktop/SSWebinar
echo "Starting MySQL Scaling Demo..."
echo "The app will be available at: http://localhost:8501"
echo "Press Ctrl+C to stop the demo"
streamlit run streamlit_demo_simple.py --server.port 8501 --server.address localhost
