"""SQLite database models and session management."""
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import json

DATABASE_URL = "sqlite:///./gerontovoice.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ConversationSession(Base):
    """Store conversation sessions."""
    __tablename__ = "conversation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    persona = Column(String, index=True)
    language = Column(String)
    user_input = Column(Text)
    ai_response = Column(Text)
    intent = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    session_id = Column(String, index=True)


class FeedbackRecord(Base):
    """Store feedback and skill analysis."""
    __tablename__ = "feedback_records"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    empathy_score = Column(Float)
    clarity_score = Column(Float)
    appropriateness_score = Column(Float)
    overall_score = Column(Float)
    suggestions = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def save_conversation(
    db,
    session_id: str,
    persona: str,
    language: str,
    user_input: str,
    ai_response: str,
    intent: Optional[str] = None,
    confidence_score: Optional[float] = None
):
    """Save a conversation turn to database."""
    session = ConversationSession(
        session_id=session_id,
        persona=persona,
        language=language,
        user_input=user_input,
        ai_response=ai_response,
        intent=intent,
        confidence_score=confidence_score
    )
    db.add(session)
    db.commit()
    return session


def save_feedback(
    db,
    session_id: str,
    empathy_score: float,
    clarity_score: float,
    appropriateness_score: float,
    overall_score: float,
    suggestions: str
):
    """Save feedback analysis to database."""
    feedback = FeedbackRecord(
        session_id=session_id,
        empathy_score=empathy_score,
        clarity_score=clarity_score,
        appropriateness_score=appropriateness_score,
        overall_score=overall_score,
        suggestions=suggestions
    )
    db.add(feedback)
    db.commit()
    return feedback

