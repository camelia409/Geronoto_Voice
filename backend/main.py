"""FastAPI backend for GerontoVoice."""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uuid
from sqlalchemy.orm import Session

from database import init_db, get_db, save_conversation, save_feedback
from rag_pipeline import RAGPipeline
from intent_detector import detect_intent, get_communication_tips
from feedback_analyzer import generate_feedback

# Initialize FastAPI app
app = FastAPI(title="GerontoVoice API", version="1.0.0")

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


# Pydantic models
class SimulateRequest(BaseModel):
    user_input: str
    persona: str  # margaret, robert, eleanor
    language: str  # en-US, ta-IN, hi-IN
    session_id: Optional[str] = None


class SimulateResponse(BaseModel):
    ai_response: str
    intent: str
    confidence_score: float
    communication_tips: list[str]
    session_id: str


class FeedbackRequest(BaseModel):
    session_id: str
    user_input: str
    persona: str
    intent: str


class FeedbackResponse(BaseModel):
    empathy_score: float
    clarity_score: float
    appropriateness_score: float
    overall_score: float
    suggestions: list[str]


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
    db: Session = Depends(get_db)
):
    """
    Simulate conversation with AI persona.
    
    Args:
        request: Simulation request with user input, persona, and language
        db: Database session
    
    Returns:
        AI response with intent detection and communication tips
    """
    try:
        # Generate or use existing session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Detect intent
        intent, confidence = detect_intent(request.user_input, request.language)
        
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
            session_id=session_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in simulation: {str(e)}")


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

