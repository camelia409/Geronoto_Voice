@echo off
echo ========================================
echo GerontoVoice Setup Script (Windows)
echo ========================================
echo.

:: Check Python
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.9 or higher.
    pause
    exit /b 1
)
echo.

:: Check Node.js
echo Checking Node.js installation...
node --version
if %errorlevel% neq 0 (
    echo ERROR: Node.js not found. Please install Node.js 18 or higher.
    pause
    exit /b 1
)
echo.

:: Check Ollama
echo Checking Ollama installation...
ollama --version
if %errorlevel% neq 0 (
    echo WARNING: Ollama not found. Please install from https://ollama.ai/download
    echo.
) else (
    echo Pulling Mistral model...
    ollama pull mistral
    echo.
)

:: Setup Backend
echo ========================================
echo Setting up Backend...
echo ========================================
cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Preparing RAG data...
python scripts/prepare_data.py

cd ..
echo.

:: Setup Frontend
echo ========================================
echo Setting up Frontend...
echo ========================================
cd frontend

echo Installing Node dependencies...
call npm install

cd ..
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application:
echo 1. Start Ollama: ollama serve
echo 2. Start Backend: start_backend.bat
echo 3. Start Frontend: start_frontend.bat
echo.
echo Then open http://localhost:5173 in your browser
echo.
pause

