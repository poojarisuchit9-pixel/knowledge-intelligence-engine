#!/bin/bash

echo "=================================================="
echo "Knowledge Intelligence Engine - Setup Script"
echo "=================================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p data/uploads
mkdir -p data/processed
mkdir -p embeddings/vectorstore
mkdir -p logs

echo ""
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "To start using the system:"
echo ""
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Start the API server:"
echo "   python -m uvicorn backend.api.main:app --reload"
echo ""
echo "3. In another terminal, start the UI:"
echo "   streamlit run ui/app.py"
echo ""
echo "4. Access the UI at:"
echo "   http://localhost:8501"
echo ""
echo "5. API docs available at:"
echo "   http://localhost:8000/docs"
echo ""
