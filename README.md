# GerontoVoice - AI Voice Simulator for Elder Care Training

A minimal AI voice simulator for training healthcare workers to communicate with elderly patients using voice interactions, multilingual support, and RAG-augmented AI responses.

## Features

- **Three Patient Personas**: Margaret (mild dementia), Robert (Type 2 diabetes), Eleanor (mobility issues)
- **English Language Support**: Full voice input/output with Web Speech API
- **RAG-Augmented Responses**: Grounded in real medical data to prevent hallucinations
- **Local & Privacy-Focused**: All processing happens locally using Ollama
- **Real-time Feedback**: Confidence scores and communication skill analysis

## Tech Stack

- **Frontend**: React + TypeScript + Vite
- **Backend**: FastAPI + Python 3.9+
- **AI Model**: Ollama with Mistral
- **RAG**: LangChain + ChromaDB + sentence-transformers
- **Database**: SQLite
- **Voice**: Web Speech API (STT/TTS)

## Prerequisites

1. **Install Python 3.9+**
2. **Install Node.js 18+**
3. **Install Ollama**: https://ollama.ai/download
4. **Pull Mistral model**: `ollama pull mistral`

> **⚠️ PowerShell Users**: If using PowerShell on Windows, prefix commands with `.\` (e.g., `.\setup.bat`). See [POWERSHELL_NOTE.md](POWERSHELL_NOTE.md) for details.

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt)
venv\Scripts\activate.bat
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt

# Download and prepare RAG data
python scripts/prepare_data.py

# Start backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 3. Access Application

Open browser at `http://localhost:5173`

## Usage

1. Select a patient persona (Margaret, Robert, or Eleanor)
2. Choose language (English, Tamil, or Hindi)
3. Click "Start Simulation"
4. Speak your interaction
5. Receive voice response from AI persona
6. View real-time feedback and confidence scores

## Project Structure

```
Geronoto_Voice/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── rag_pipeline.py         # RAG setup with LangChain
│   ├── database.py             # SQLite database models
│   ├── intent_detector.py      # Intent detection logic
│   ├── feedback_analyzer.py    # Skill analysis with scikit-learn
│   ├── requirements.txt
│   ├── scripts/
│   │   └── prepare_data.py     # Data preparation script
│   └── data/
│       ├── raw/                # Raw downloaded data
│       └── processed/          # Processed chunks
├── frontend/
│   ├── src/
│   │   ├── App.tsx            # Main application
│   │   ├── components/
│   │   │   ├── PersonaSelector.tsx
│   │   │   ├── LanguageSelector.tsx
│   │   │   ├── VoiceSimulator.tsx
│   │   │   └── FeedbackDisplay.tsx
│   │   ├── services/
│   │   │   ├── api.ts         # Backend API calls
│   │   │   └── speech.ts      # Web Speech API wrapper
│   │   └── types/
│   │       └── index.ts       # TypeScript interfaces
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
└── README.md
```

## Data Sources

The RAG pipeline uses:
- NIH guidelines on dementia, diabetes, and mobility issues
- Communication scripts from medical centers
- Elder care conversation datasets
- Multilingual dementia transcripts

## License

MIT License - For educational purposes only

