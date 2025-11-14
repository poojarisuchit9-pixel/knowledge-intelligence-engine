#!/bin/bash

echo "Starting Knowledge Intelligence Engine UI..."
echo "UI will be available at: http://localhost:8501"
echo ""
echo "Make sure the API is running first!"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start Streamlit
streamlit run ui/app.py
