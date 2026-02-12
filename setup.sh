#!/bin/bash

echo "============================================"
echo "RAG System - Setup Script"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

echo "[1/4] Python found:"
python3 --version

# Create virtual environment
echo ""
echo "[2/4] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error creating virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo ""
echo "[3/4] Activating virtual environment and installing dependencies..."
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    exit 1
fi

# Check Ollama
echo ""
echo "[4/4] Checking Ollama installation..."
python3 -c "import requests; requests.get('http://localhost:11434/api/tags', timeout=5); print('✓ Ollama is running')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠ Warning: Ollama is not running!"
    echo ""
    echo "Please ensure:"
    echo "1. Ollama is installed from https://ollama.ai/"
    echo "2. Start Ollama with: ollama serve"
    echo "3. Download a model: ollama pull mistral"
    echo ""
fi

echo ""
echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "To start the application:"
echo "  python3 app.py"
echo ""
echo "Access the web interface at: http://localhost:5000"
echo ""
