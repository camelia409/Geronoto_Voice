#!/bin/bash

echo "========================================"
echo "GerontoVoice Setup Script (Linux/Mac)"
echo "========================================"
echo ""

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python not found. Please install Python 3.9 or higher."
    exit 1
fi
python3 --version
echo ""

# Check Node.js
echo "Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js not found. Please install Node.js 18 or higher."
    exit 1
fi
node --version
echo ""

# Check Ollama
echo "Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "WARNING: Ollama not found. Please install from https://ollama.ai/download"
    echo ""
else
    echo "Pulling Mistral model..."
    ollama pull mistral
    echo ""
fi

# Setup Backend
echo "========================================"
echo "Setting up Backend..."
echo "========================================"
cd backend

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Preparing RAG data..."
python scripts/prepare_data.py

cd ..
echo ""

# Setup Frontend
echo "========================================"
echo "Setting up Frontend..."
echo "========================================"
cd frontend

echo "Installing Node dependencies..."
npm install

cd ..
echo ""

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To start the application:"
echo "1. Start Ollama: ollama serve"
echo "2. Start Backend: ./start_backend.sh"
echo "3. Start Frontend: ./start_frontend.sh"
echo ""
echo "Then open http://localhost:5173 in your browser"
echo ""

# Make startup scripts executable
chmod +x start_backend.sh
chmod +x start_frontend.sh

