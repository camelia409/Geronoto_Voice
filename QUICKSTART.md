# GerontoVoice - Quick Start Guide

Get up and running with GerontoVoice in 10 minutes!

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.9 or higher installed
- [ ] Node.js 18 or higher installed
- [ ] Ollama installed from https://ollama.ai/download
- [ ] At least 4GB of free RAM
- [ ] Internet connection (for initial setup)
- [ ] Working microphone (for voice input)

## Fast Setup (Automated)

### Windows
```bash
# PowerShell (recommended)
.\setup.bat

# Or Command Prompt
setup.bat
```

### Linux/Mac
```bash
# Make setup script executable and run
chmod +x setup.sh
./setup.sh
```

This will automatically:
1. Create Python virtual environment
2. Install all Python dependencies
3. Pull Mistral model from Ollama
4. Prepare RAG data
5. Install Node.js dependencies

## Manual Setup (Step by Step)

### Step 1: Install Ollama and Mistral
```bash
# Install Ollama from https://ollama.ai/download
# Then pull the Mistral model:
ollama pull mistral
```

### Step 2: Setup Backend
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Prepare RAG data (takes 1-2 minutes)
python scripts/prepare_data.py
```

### Step 3: Setup Frontend
```bash
cd frontend

# Install dependencies
npm install
```

## Running the Application

You need **3 terminal windows**:

### Terminal 1: Start Ollama
```bash
ollama serve
```
Leave this running.

### Terminal 2: Start Backend
```bash
# Windows PowerShell
.\start_backend.bat

# Windows Command Prompt
start_backend.bat

# Linux/Mac
chmod +x start_backend.sh
./start_backend.sh
```

Wait for message: `Application startup complete`

### Terminal 3: Start Frontend
```bash
# Windows PowerShell
.\start_frontend.bat

# Windows Command Prompt
start_frontend.bat

# Linux/Mac
chmod +x start_frontend.sh
./start_frontend.sh
```

Wait for message: `Local: http://localhost:5173/`

## Access the Application

Open your browser and go to: **http://localhost:5173**

## First Time Usage

1. **Select a Persona**: Choose Margaret, Robert, or Eleanor
2. **Select Language**: English, Tamil, or Hindi
3. **Click "Start Simulation"**
4. **Start Talking**: 
   - Click the microphone button (🎤) to use voice input
   - OR type your message in the text box
5. **Listen to Response**: The AI will respond in character
6. **View Feedback**: See real-time communication scores on the right

## Test Your Setup

### Test Backend
Open http://localhost:8000/health in your browser.

You should see:
```json
{
  "status": "healthy",
  "database": "connected",
  "ollama": "connected"
}
```

### Test Frontend
1. The homepage should load at http://localhost:5173
2. You should see three persona cards
3. Language dropdown should be visible

### Test Voice Input
1. Start a simulation
2. Click the microphone button
3. Your browser will ask for microphone permission - **Click Allow**
4. Speak clearly: "Hello, how are you feeling today?"
5. The AI should respond with voice

## Common First-Time Issues

### "Ollama connection refused"
**Solution**: Make sure `ollama serve` is running in Terminal 1

### "Speech recognition not supported"
**Solution**: Use Chrome, Edge, or Safari (best support for Web Speech API)

### "Microphone permission denied"
**Solution**: 
- Click the lock icon in the address bar
- Allow microphone access
- Refresh the page

### Slow first response
**Normal**: First AI response takes 10-20 seconds while models load. Subsequent responses are much faster.

### Cannot connect to backend
**Solution**: 
- Ensure backend is running on port 8000
- Check firewall isn't blocking the connection
- Try accessing http://localhost:8000/health directly

## Example Conversations

### With Margaret (Dementia)
**You**: "Hi Margaret, have you taken your medication today?"

**AI**: "Oh, I'm not sure dear. Did I? I can't quite remember. Can you remind me what pills I'm supposed to take?"

### With Robert (Diabetes)
**You**: "Good morning Robert. How's your blood sugar today?"

**AI**: "Good morning. I checked it earlier - it was 165. A bit high, I think. I'm trying to be careful with what I eat."

### With Eleanor (Mobility)
**You**: "Would you like help getting to the dining room, Eleanor?"

**AI**: "Yes, please. I'm feeling a bit unsteady today. My legs are weak and I'm worried about falling. Could you help me with my walker?"

## Tips for Best Results

1. **Speak Clearly**: Enunciate when using voice input
2. **Wait for Response**: Don't interrupt while AI is speaking
3. **Be Empathetic**: The feedback system rewards empathetic communication
4. **Use Simple Language**: Especially with Margaret (dementia)
5. **Be Patient**: First response is slower, then it speeds up

## What to Expect

### Real-Time Feedback Shows:
- **Detected Intent**: What type of interaction (medication, help, symptoms, etc.)
- **Confidence Score**: How confident the system is about the intent
- **Communication Tips**: Suggestions for the detected intent
- **Skill Scores**: 
  - Empathy (0-100%)
  - Clarity (0-100%)
  - Appropriateness (0-100%)
  - Overall score
- **Suggestions**: Specific feedback on your communication

### The AI Will:
- Stay in character as the selected persona
- Show characteristics of their condition
- Respond based on medical facts (RAG-grounded)
- Speak in the selected language
- Be empathetic and realistic

## Language Support

### English (en-US)
Full support with best voice quality.

### Tamil (ta-IN)
Supported. May require Tamil language pack on your system.

### Hindi (hi-IN)
Supported. May require Hindi language pack on your system.

**Note**: Voice quality for Tamil/Hindi depends on your system's available voices. Install language packs for best results:
- **Windows**: Settings → Time & Language → Language
- **Mac**: System Preferences → Accessibility → Speech
- **Linux**: Install appropriate TTS packages

## Next Steps

Once you're comfortable:

1. Try different personas to see how communication strategies differ
2. Experiment with different languages
3. Pay attention to the feedback scores
4. Try different types of interactions (medication, symptoms, help, concerns)
5. Review conversation history to improve your skills

## Need Help?

- **Troubleshooting**: See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Detailed Setup**: See [README.md](README.md)
- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)

## Shutting Down

To stop the application:

1. Press `Ctrl+C` in each terminal window
2. Click "Stop Simulation" in the web interface
3. Close your browser tab

---

**Happy Training!** 🎉

Remember: This is an educational tool. Always consult real medical professionals for actual patient care.

