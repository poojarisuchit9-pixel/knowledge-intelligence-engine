#!/bin/bash

echo "Starting Knowledge Intelligence Engine API..."
echo "API will be available at: http://localhost:8000"
echo "API documentation at: http://localhost:8000/docs"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start the API server
python -m uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
