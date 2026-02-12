@echo off
echo ============================================
echo RAG System - Setup Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python found: 
python --version

REM Create virtual environment
echo.
echo [2/4] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    python -m venv venv
    if errorlevel 1 (
        echo Error creating virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo.
echo [3/4] Activating virtual environment and installing dependencies...
call venv\Scripts\activate.bat

REM Install requirements
pip install -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    pause
    exit /b 1
)

REM Check Ollama
echo.
echo [4/4] Checking Ollama installation...
python -c "import requests; requests.get('http://localhost:11434/api/tags', timeout=5); print('✓ Ollama is running')" 2>nul
if errorlevel 1 (
    echo.
    echo ⚠ Warning: Ollama is not running!
    echo.
    echo Please ensure:
    echo 1. Ollama is installed from https://ollama.ai/
    echo 2. Start Ollama with: ollama serve
    echo 3. Download a model: ollama pull mistral
    echo.
)

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo To start the application:
echo   python app.py
echo.
echo Access the web interface at: http://localhost:5000
echo.
pause
