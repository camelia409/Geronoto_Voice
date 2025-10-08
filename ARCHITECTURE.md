# GerontoVoice Architecture

## System Overview

GerontoVoice is a full-stack application that combines React frontend, FastAPI backend, Ollama AI, and RAG (Retrieval Augmented Generation) to create a realistic voice simulation for elder care training.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              React Frontend (Port 5173)                  │   │
│  │                                                           │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │   │
│  │  │   Persona    │  │   Language   │  │    Voice     │  │   │
│  │  │   Selector   │  │   Selector   │  │  Simulator   │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  │   │
│  │                                                           │   │
│  │  ┌──────────────────────────────────────────────────┐   │   │
│  │  │          Feedback Display Component              │   │   │
│  │  │  - Intent Detection                              │   │   │
│  │  │  - Confidence Score                              │   │   │
│  │  │  - Communication Skills Analysis                 │   │   │
│  │  └──────────────────────────────────────────────────┘   │   │
│  │                                                           │   │
│  │  Services:                                               │   │
│  │  ┌──────────────┐         ┌──────────────┐             │   │
│  │  │  API Service │         │ Speech API   │             │   │
│  │  │   (Axios)    │         │  Wrapper     │             │   │
│  │  └──────────────┘         └──────────────┘             │   │
│  └───────────────┬───────────────────────┬─────────────────┘   │
│                  │                       │                      │
│                  │ HTTP Requests         │ Web Speech API       │
│                  │                       │ (STT/TTS)            │
└──────────────────┼───────────────────────┼──────────────────────┘
                   │                       │
                   │                       ▼
                   │              ┌────────────────┐
                   │              │    Browser     │
                   │              │  Speech API    │
                   │              │  - Recognition │
                   │              │  - Synthesis   │
                   │              └────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│               FastAPI Backend (Port 8000)                        │
│                                                                   │
│  Endpoints:                                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  POST /simulate                                           │   │
│  │  - Receives user input                                   │   │
│  │  - Detects intent                                        │   │
│  │  - Retrieves RAG context                                 │   │
│  │  - Generates AI response                                 │   │
│  │  - Returns response + metadata                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  POST /feedback                                          │   │
│  │  - Analyzes communication skills                        │   │
│  │  - Returns scores and suggestions                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  Core Modules:                                                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐               │
│  │  Intent    │  │    RAG     │  │  Feedback  │               │
│  │  Detector  │  │  Pipeline  │  │  Analyzer  │               │
│  └────────────┘  └────────────┘  └────────────┘               │
│       │                │                │                        │
│       │                │                │                        │
│       ▼                ▼                ▼                        │
│  ┌─────────────────────────────────────────────┐               │
│  │         Database Module (SQLite)            │               │
│  │  - Conversation sessions                    │               │
│  │  - Feedback records                         │               │
│  └─────────────────────────────────────────────┘               │
└───────────────┬───────────────────┬─────────────────────────────┘
                │                   │
                │                   │
                ▼                   ▼
┌───────────────────────┐  ┌───────────────────────┐
│   ChromaDB            │  │   Ollama (Mistral)    │
│   Vector Store        │  │   AI Model            │
│                       │  │                       │
│ ┌───────────────────┐ │  │ ┌───────────────────┐ │
│ │  Medical Context  │ │  │ │  Generate persona │ │
│ │  - NIH Guidelines │ │  │ │  responses        │ │
│ │  - Communication  │ │  │ │  - Margaret       │ │
│ │    Scripts        │ │  │ │  - Robert         │ │
│ │  - Sample         │ │  │ │  - Eleanor        │ │
│ │    Conversations  │ │  │ └───────────────────┘ │
│ │  - Multilingual   │ │  │                       │
│ │    Data           │ │  │  Port: 11434          │
│ └───────────────────┘ │  └───────────────────────┘
│                       │
│ Embeddings:           │
│ distiluse-base-       │
│ multilingual-cased-v2 │
└───────────────────────┘
```

## Data Flow

### 1. User Input Flow
```
User speaks/types
    ↓
Web Speech API (STT) OR Text Input
    ↓
Frontend captures transcript
    ↓
POST /simulate {user_input, persona, language}
    ↓
Backend receives request
```

### 2. Intent Detection Flow
```
User input text
    ↓
Intent Detector (keyword matching)
    ↓
Multilingual keyword lookup
    ↓
Intent + Confidence score
    ↓
Communication tips generated
```

### 3. RAG Flow
```
User input
    ↓
Embed query (sentence-transformers)
    ↓
Query ChromaDB vector store
    ↓
Retrieve top 3 relevant chunks
    ↓
Context added to prompt
    ↓
Prompt sent to Ollama/Mistral
    ↓
Grounded AI response generated
```

### 4. Response Generation Flow
```
Build persona-specific prompt
    ↓
Add RAG context
    ↓
Add language instruction
    ↓
Send to Ollama (Mistral model)
    ↓
AI generates in-character response
    ↓
Clean and format response
    ↓
Return to frontend
```

### 5. Feedback Analysis Flow
```
User input text
    ↓
Feedback Analyzer
    ↓
Calculate scores:
  - Empathy (keyword analysis)
  - Clarity (sentence structure)
  - Appropriateness (persona context)
    ↓
Generate suggestions
    ↓
POST /feedback
    ↓
Save to database
    ↓
Return to frontend
```

### 6. Voice Output Flow
```
AI response text
    ↓
Frontend Speech Service
    ↓
Web Speech API (TTS)
    ↓
Browser speaks response
    ↓
User hears AI response
```

## Component Details

### Frontend Components

#### PersonaSelector
- **Purpose**: Select patient persona (Margaret, Robert, Eleanor)
- **Props**: personas list, selected persona, onChange handler
- **State**: Disabled during active simulation

#### LanguageSelector
- **Purpose**: Choose language (en-US, ta-IN, hi-IN)
- **Props**: languages list, selected language, onChange handler
- **Updates**: Speech service language setting

#### VoiceSimulator
- **Purpose**: Main conversation interface
- **Features**:
  - Start/Stop simulation
  - Voice input (microphone button)
  - Text input (keyboard)
  - Conversation history display
  - Real-time status indicators
- **State**: listening, speaking, conversation history

#### FeedbackDisplay
- **Purpose**: Show real-time feedback
- **Displays**:
  - Intent detection with confidence
  - Communication tips
  - Skill scores (empathy, clarity, appropriateness)
  - Overall score
  - Suggestions for improvement

### Backend Modules

#### main.py (FastAPI App)
- **Endpoints**:
  - `GET /`: API info
  - `GET /health`: Health check
  - `POST /simulate`: Main conversation endpoint
  - `POST /feedback`: Feedback analysis
  - `POST /rag/reset`: Reset RAG collection (admin)
- **Middleware**: CORS for frontend access

#### rag_pipeline.py
- **Classes**:
  - `EmbeddingFunction`: Wrapper for sentence-transformers
  - `RAGPipeline`: Main RAG implementation
- **Functions**:
  - `add_documents()`: Add documents to vector store
  - `retrieve_context()`: Retrieve relevant chunks
  - `generate_response()`: Generate AI response with context
  - `chunk_documents()`: Split documents into chunks

#### database.py
- **Models**:
  - `ConversationSession`: Store conversation turns
  - `FeedbackRecord`: Store feedback analyses
- **Functions**:
  - `init_db()`: Initialize database tables
  - `save_conversation()`: Save conversation turn
  - `save_feedback()`: Save feedback record

#### intent_detector.py
- **Data**: Multilingual keyword mappings
- **Functions**:
  - `detect_intent()`: Keyword-based intent detection
  - `get_communication_tips()`: Context-specific tips

#### feedback_analyzer.py
- **Functions**:
  - `analyze_empathy()`: Score empathy indicators
  - `analyze_clarity()`: Score communication clarity
  - `analyze_appropriateness()`: Score persona appropriateness
  - `generate_feedback()`: Comprehensive feedback

### Services

#### API Service (api.ts)
- Axios-based HTTP client
- Methods:
  - `simulate()`: Call /simulate endpoint
  - `getFeedback()`: Call /feedback endpoint
  - `healthCheck()`: Check backend status

#### Speech Service (speech.ts)
- Web Speech API wrapper
- Methods:
  - `startListening()`: Start speech recognition
  - `stopListening()`: Stop recognition
  - `speak()`: Text-to-speech
  - `stopSpeaking()`: Cancel speech
  - `setLanguage()`: Change language

## Database Schema

### conversation_sessions
```sql
id: INTEGER PRIMARY KEY
persona: STRING
language: STRING
user_input: TEXT
ai_response: TEXT
intent: STRING
confidence_score: FLOAT
timestamp: DATETIME
session_id: STRING
```

### feedback_records
```sql
id: INTEGER PRIMARY KEY
session_id: STRING
empathy_score: FLOAT
clarity_score: FLOAT
appropriateness_score: FLOAT
overall_score: FLOAT
suggestions: TEXT
timestamp: DATETIME
```

## RAG Implementation

### Document Processing
1. **Load**: Medical guidelines, communication scripts, examples
2. **Chunk**: Split into 500-char chunks with 50-char overlap
3. **Embed**: Using multilingual sentence-transformers
4. **Store**: In ChromaDB with metadata

### Retrieval
1. **Query**: Embed user input
2. **Search**: Find top-k similar chunks in ChromaDB
3. **Return**: Relevant medical context

### Augmentation
1. **Build Prompt**: Persona + characteristics + context + user input
2. **Generate**: Send to Ollama/Mistral
3. **Ground**: AI response anchored to retrieved facts

## Multilingual Support

### Levels
1. **Intent Keywords**: Translated keywords for detection
2. **Medical Content**: Multilingual RAG data
3. **UI Text**: Language selector
4. **Voice**: Web Speech API with language-specific voices

### Implementation
- Frontend: Language code (en-US, ta-IN, hi-IN)
- Backend: Language-aware intent detection
- RAG: Retrieve from multilingual corpus
- AI: Language instruction in prompt
- TTS: Browser-native language support

## Security & Privacy

### Local Processing
- All AI processing via local Ollama
- No cloud API calls
- Data stays on user's machine

### Data Storage
- SQLite database (local file)
- ChromaDB vector store (local directory)
- No external data transmission

### Permissions
- Microphone access (user approval required)
- Browser speech API (built-in permissions)

## Performance Considerations

### Optimization Points
1. **Embedding Cache**: Reuse embeddings when possible
2. **Model Loading**: Keep Ollama running to avoid cold starts
3. **Chunk Size**: Balance between context and speed
4. **Batch Processing**: Process multiple documents together
5. **Connection Pooling**: Reuse database connections

### Bottlenecks
1. **First Response**: Model loading (10-20s)
2. **Embedding Generation**: ~1-2s per query
3. **Vector Search**: Fast (<100ms)
4. **AI Generation**: 2-5s per response

## Scalability

### Current Limitations
- Single user (local deployment)
- SQLite (not for concurrent access)
- No authentication/authorization

### Production Considerations
- Replace SQLite with PostgreSQL
- Add user authentication
- Deploy on cloud infrastructure
- Use GPU for embeddings
- Add caching layer (Redis)
- Implement rate limiting
- Add monitoring and logging

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 + TypeScript | UI framework |
| Build Tool | Vite | Fast development build |
| Styling | CSS3 | Custom responsive styles |
| HTTP Client | Axios | API communication |
| Voice | Web Speech API | STT/TTS |
| Backend | FastAPI | REST API framework |
| Database | SQLite + SQLAlchemy | Data persistence |
| Vector Store | ChromaDB | Embedding storage/search |
| Embeddings | sentence-transformers | Multilingual embeddings |
| AI Model | Ollama + Mistral | LLM for responses |
| RAG | LangChain | RAG pipeline |
| ML | scikit-learn | Feedback analysis |

## Development Workflow

### Adding New Features
1. Update types/interfaces (TypeScript)
2. Implement backend logic (Python)
3. Create/update API endpoints
4. Build frontend component
5. Connect via API service
6. Test end-to-end
7. Update documentation

### Testing Strategy
- **Backend**: pytest for unit/integration tests
- **Frontend**: Manual testing + browser console
- **API**: curl/Postman for endpoint testing
- **Voice**: Real microphone/speaker testing
- **RAG**: Verify retrieval quality

## Future Enhancements

### Potential Improvements
1. **Advanced NLU**: Replace keyword matching with ML model
2. **Emotion Detection**: Analyze tone from voice input
3. **More Personas**: Additional patient conditions
4. **Session Analytics**: Detailed performance tracking
5. **Adaptive Difficulty**: Adjust complexity based on skill
6. **Collaborative Mode**: Multi-user scenarios
7. **Custom Data**: User-uploadable medical sources
8. **Export Reports**: PDF summaries of training sessions
9. **Mobile App**: React Native version
10. **Video Avatars**: Visual representation of personas

---

This architecture supports the core goal: **realistic, grounded, multilingual voice simulation for elder care training with privacy-focused local processing.**

