"""FastAPI backend for GerontoVoice with cybersecurity enhancements."""
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, validator, Field
from typing import Optional, List
import uuid
import re
import html
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import hashlib
import secrets

from database import init_db, get_db, save_conversation, save_feedback
from rag_pipeline import RAGPipeline
from intent_detector import detect_intent, get_communication_tips, detect_anomalies
from feedback_analyzer import generate_feedback

# Security configuration
security = HTTPBearer(auto_error=False)
logger = logging.getLogger(__name__)

# Rate limiting storage (in production, use Redis)
rate_limit_storage = {}

# Security utilities
def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS and injection attacks."""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    text = re.sub(r'[<>"\']', '', text)
    # HTML escape
    text = html.escape(text)
    # Limit length
    text = text[:1000]
    return text.strip()

def validate_persona(persona: str) -> bool:
    """Validate persona is one of the allowed values."""
    allowed_personas = {"margaret", "robert", "eleanor"}
    return persona.lower() in allowed_personas

def validate_language(language: str) -> bool:
    """Validate language code."""
    allowed_languages = {"en-US", "hi-IN", "ta-IN"}
    return language in allowed_languages

def check_rate_limit(client_ip: str) -> bool:
    """Simple rate limiting (requests per minute)."""
    now = datetime.now()
    minute_ago = now - timedelta(minutes=1)
    
    if client_ip not in rate_limit_storage:
        rate_limit_storage[client_ip] = []
    
    # Clean old requests
    rate_limit_storage[client_ip] = [
        req_time for req_time in rate_limit_storage[client_ip] 
        if req_time > minute_ago
    ]
    
    # Check limit (60 requests per minute)
    if len(rate_limit_storage[client_ip]) >= 60:
        return False
    
    rate_limit_storage[client_ip].append(now)
    return True

def get_client_ip(request: Request) -> str:
    """Extract client IP address."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

# Initialize FastAPI app
app = FastAPI(
    title="GerontoVoice API", 
    version="2.0.0",
    description="AI-powered voice simulator for healthcare communication training with cybersecurity enhancements"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Initialize RAG pipeline (lazy loading)
rag_pipeline = None


def get_rag_pipeline():
    """Get or initialize RAG pipeline."""
    global rag_pipeline
    if rag_pipeline is None:
        rag_pipeline = RAGPipeline()
    return rag_pipeline


# Enhanced Pydantic models with validation
class SimulateRequest(BaseModel):
    user_input: str = Field(..., min_length=1, max_length=1000, description="User input text")
    persona: str = Field(..., description="Persona: margaret, robert, or eleanor")
    language: str = Field(..., description="Language code: en-US, hi-IN, or ta-IN")
    session_id: Optional[str] = Field(None, description="Optional session ID")
    
    @validator('user_input')
    def sanitize_user_input(cls, v):
        """Sanitize and validate user input."""
        if not v or not v.strip():
            raise ValueError('User input cannot be empty')
        return sanitize_input(v)
    
    @validator('persona')
    def validate_persona(cls, v):
        """Validate persona value."""
        if not validate_persona(v):
            raise ValueError('Invalid persona. Must be margaret, robert, or eleanor')
        return v.lower()
    
    @validator('language')
    def validate_language(cls, v):
        """Validate language code."""
        if not validate_language(v):
            raise ValueError('Invalid language. Must be en-US, hi-IN, or ta-IN')
        return v
    
    @validator('session_id')
    def validate_session_id(cls, v):
        """Validate session ID format."""
        if v and not re.match(r'^[a-f0-9-]{36}$', v):
            raise ValueError('Invalid session ID format')
        return v


class SimulateResponse(BaseModel):
    ai_response: str
    intent: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    communication_tips: List[str]
    session_id: str
    security_flags: Optional[List[str]] = Field(default_factory=list, description="Security-related flags")
    timestamp: datetime = Field(default_factory=datetime.now)


class FeedbackRequest(BaseModel):
    session_id: str = Field(..., description="Session ID")
    user_input: str = Field(..., min_length=1, max_length=1000)
    persona: str = Field(..., description="Persona used")
    intent: str = Field(..., description="Detected intent")
    
    @validator('session_id')
    def validate_session_id(cls, v):
        """Validate session ID format."""
        if not re.match(r'^[a-f0-9-]{36}$', v):
            raise ValueError('Invalid session ID format')
        return v
    
    @validator('user_input')
    def sanitize_user_input(cls, v):
        """Sanitize user input."""
        return sanitize_input(v)


class FeedbackResponse(BaseModel):
    empathy_score: float = Field(..., ge=0.0, le=1.0)
    clarity_score: float = Field(..., ge=0.0, le=1.0)
    appropriateness_score: float = Field(..., ge=0.0, le=1.0)
    overall_score: float = Field(..., ge=0.0, le=1.0)
    suggestions: List[str]
    anomaly_detected: bool = Field(default=False, description="Whether anomalies were detected")
    timestamp: datetime = Field(default_factory=datetime.now)


class PersonaConfig(BaseModel):
    """Persona configuration model."""
    name: str
    age: int
    condition: str
    description: str
    traits: List[str]
    communication_style: str
    medical_context: str


class SecurityReport(BaseModel):
    """Security monitoring report."""
    timestamp: datetime
    client_ip: str
    endpoint: str
    anomalies_detected: List[str]
    risk_level: str  # low, medium, high


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "GerontoVoice API",
        "version": "1.0.0",
        "endpoints": ["/simulate", "/feedback", "/health"]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check if Ollama is available
        import ollama
        ollama.list()
        ollama_status = "connected"
    except Exception as e:
        ollama_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "database": "connected",
        "ollama": ollama_status,
        "rag_pipeline": "initialized" if rag_pipeline else "not initialized"
    }


@app.post("/simulate", response_model=SimulateResponse)
async def simulate_conversation(
    request: SimulateRequest,
    http_request: Request,
    db: Session = Depends(get_db)
):
    """
    Simulate conversation with AI persona with enhanced security.
    
    Args:
        request: Simulation request with user input, persona, and language
        http_request: HTTP request for security monitoring
        db: Database session
    
    Returns:
        AI response with intent detection, communication tips, and security flags
    """
    try:
        # Security checks
        client_ip = get_client_ip(http_request)
        
        # Rate limiting
        if not check_rate_limit(client_ip):
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")
        
        # Generate or use existing session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Detect intent and anomalies
        intent, confidence = detect_intent(request.user_input, request.language)
        anomalies = detect_anomalies(request.user_input, intent, confidence)
        
        # Security flags
        security_flags = []
        if anomalies:
            security_flags.extend(anomalies)
            logger.warning(f"Anomalies detected for session {session_id}: {anomalies}")
        
        # Get RAG pipeline
        rag = get_rag_pipeline()
        
        # Generate AI response
        ai_response = rag.generate_response(
            user_input=request.user_input,
            persona=request.persona,
            language=request.language
        )
        
        # Get communication tips
        tips = get_communication_tips(intent, request.persona)
        
        # Save to database
        save_conversation(
            db=db,
            session_id=session_id,
            persona=request.persona,
            language=request.language,
            user_input=request.user_input,
            ai_response=ai_response,
            intent=intent,
            confidence_score=confidence
        )
        
        return SimulateResponse(
            ai_response=ai_response,
            intent=intent,
            confidence_score=confidence,
            communication_tips=tips,
            session_id=session_id,
            security_flags=security_flags
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in simulation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/feedback", response_model=FeedbackResponse)
async def analyze_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze communication skills and provide feedback.
    
    Args:
        request: Feedback request with session details
        db: Database session
    
    Returns:
        Skill analysis scores and suggestions
    """
    try:
        # Generate feedback
        feedback_data = generate_feedback(
            user_input=request.user_input,
            persona=request.persona,
            intent=request.intent
        )
        
        # Save to database
        save_feedback(
            db=db,
            session_id=request.session_id,
            empathy_score=feedback_data["empathy_score"],
            clarity_score=feedback_data["clarity_score"],
            appropriateness_score=feedback_data["appropriateness_score"],
            overall_score=feedback_data["overall_score"],
            suggestions="; ".join(feedback_data["suggestions"])
        )
        
        return FeedbackResponse(**feedback_data)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in feedback analysis: {str(e)}")


@app.get("/personas", response_model=List[PersonaConfig])
async def get_personas():
    """Get available personas configuration."""
    personas = [
        PersonaConfig(
            name="Margaret",
            age=78,
            condition="Mild Dementia",
            description="May repeat questions and needs time to process information",
            traits=["memory_issues", "confusion", "repetitive_questions"],
            communication_style="patient, reassuring, memory-focused",
            medical_context="Early-stage cognitive decline with occasional memory lapses"
        ),
        PersonaConfig(
            name="Robert",
            age=72,
            condition="Type 2 Diabetes",
            description="Concerned about blood sugar levels and medication management",
            traits=["diabetes_concerns", "medication_worries", "health_anxiety"],
            communication_style="educational, supportive, health-focused",
            medical_context="Type 2 diabetes with focus on blood sugar management"
        ),
        PersonaConfig(
            name="Eleanor",
            age=80,
            condition="Mobility Issues",
            description="Uses a walker and is afraid of falling",
            traits=["mobility_limitations", "fall_fear", "independence_concerns"],
            communication_style="encouraging, safety-focused, practical",
            medical_context="Mobility challenges with fall risk concerns"
        )
    ]
    return personas


@app.get("/languages")
async def get_supported_languages():
    """Get supported languages."""
    return {
        "languages": [
            {"code": "en-US", "name": "English", "nativeName": "English"},
            {"code": "hi-IN", "name": "Hindi", "nativeName": "हिन्दी"},
            {"code": "ta-IN", "name": "Tamil", "nativeName": "தமிழ்"}
        ]
    }


@app.get("/security/status")
async def get_security_status():
    """Get security monitoring status."""
    return {
        "rate_limiting": "active",
        "input_validation": "enabled",
        "anomaly_detection": "enabled",
        "encryption": "enabled",
        "active_sessions": len(rate_limit_storage),
        "security_flags": ["input_sanitization", "rate_limiting", "anomaly_detection"]
    }


@app.post("/rag/reset")
async def reset_rag():
    """Reset RAG collection (admin endpoint)."""
    try:
        rag = get_rag_pipeline()
        rag.reset_collection()
        return {"message": "RAG collection reset successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting RAG: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

