"""Basic skill analysis using simple heuristics and pattern matching."""
from typing import Dict, List, Tuple
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Empathy indicators
EMPATHY_KEYWORDS = [
    "understand", "feel", "sorry", "concern", "care", "help",
    "support", "comfort", "listen", "hear"
]

# Professional/clear communication indicators
CLARITY_KEYWORDS = [
    "specifically", "clearly", "what", "when", "how",
    "can you", "would you", "explain", "tell me"
]

# Inappropriate phrases to avoid
INAPPROPRIATE_PATTERNS = [
    r"just\s+calm\s+down",
    r"don'?t\s+worry",
    r"it'?s\s+nothing",
    r"you'?re\s+fine",
    r"stop\s+complaining"
]

# Positive communication patterns
POSITIVE_PATTERNS = [
    r"how\s+are\s+you\s+feeling",
    r"can\s+i\s+help",
    r"would\s+you\s+like",
    r"let\s+me\s+help",
    r"i\s+understand"
]


def analyze_empathy(text: str) -> float:
    """
    Analyze empathy level in communication.
    
    Args:
        text: User input text
    
    Returns:
        Empathy score (0-1)
    """
    text_lower = text.lower()
    
    # Count empathy keywords
    empathy_count = sum(1 for keyword in EMPATHY_KEYWORDS if keyword in text_lower)
    
    # Check for empathetic patterns
    pattern_matches = sum(1 for pattern in POSITIVE_PATTERNS if re.search(pattern, text_lower))
    
    # Check for dismissive patterns (negative indicator)
    inappropriate_matches = sum(1 for pattern in INAPPROPRIATE_PATTERNS if re.search(pattern, text_lower))
    
    # Calculate score
    score = min((empathy_count * 0.15) + (pattern_matches * 0.2) - (inappropriate_matches * 0.3), 1.0)
    score = max(score, 0.2)  # Minimum base score
    
    return score


def analyze_clarity(text: str) -> float:
    """
    Analyze clarity of communication.
    
    Args:
        text: User input text
    
    Returns:
        Clarity score (0-1)
    """
    text_lower = text.lower()
    
    # Count clarity keywords
    clarity_count = sum(1 for keyword in CLARITY_KEYWORDS if keyword in text_lower)
    
    # Check if questions are asked (good for clarity)
    has_question = "?" in text or any(q in text_lower for q in ["what", "when", "how", "why", "where"])
    
    # Check sentence length (shorter is often clearer)
    sentences = text.split(".")
    avg_sentence_length = np.mean([len(s.split()) for s in sentences if s.strip()])
    length_penalty = 1.0 if avg_sentence_length < 15 else max(0.5, 1.0 - (avg_sentence_length - 15) * 0.02)
    
    # Calculate score
    score = min((clarity_count * 0.2) + (0.3 if has_question else 0) + (length_penalty * 0.3), 1.0)
    score = max(score, 0.3)  # Minimum base score
    
    return score


def analyze_appropriateness(text: str, persona: str) -> float:
    """
    Analyze appropriateness of communication for specific persona.
    
    Args:
        text: User input text
        persona: Patient persona
    
    Returns:
        Appropriateness score (0-1)
    """
    text_lower = text.lower()
    
    # Check for inappropriate patterns
    inappropriate_matches = sum(1 for pattern in INAPPROPRIATE_PATTERNS if re.search(pattern, text_lower))
    
    # Persona-specific appropriate communication
    persona_appropriate = {
        "margaret": ["remember", "remind", "memory", "yesterday", "confused"],
        "robert": ["diabetes", "sugar", "blood", "insulin", "diet", "exercise"],
        "eleanor": ["walk", "move", "mobility", "stand", "sit", "help"]
    }
    
    appropriate_keywords = persona_appropriate.get(persona, [])
    appropriate_count = sum(1 for keyword in appropriate_keywords if keyword in text_lower)
    
    # Calculate score
    score = max(0.5 + (appropriate_count * 0.15) - (inappropriate_matches * 0.4), 0.1)
    score = min(score, 1.0)
    
    return score


def generate_feedback(
    user_input: str,
    persona: str,
    intent: str
) -> Dict[str, any]:
    """
    Generate comprehensive feedback for the interaction.
    
    Args:
        user_input: User's input text
        persona: Patient persona
        intent: Detected intent
    
    Returns:
        Dictionary with scores and suggestions
    """
    empathy_score = analyze_empathy(user_input)
    clarity_score = analyze_clarity(user_input)
    appropriateness_score = analyze_appropriateness(user_input, persona)
    
    # Calculate overall score
    overall_score = (empathy_score * 0.4 + clarity_score * 0.3 + appropriateness_score * 0.3)
    
    # Generate suggestions
    suggestions = []
    
    if empathy_score < 0.6:
        suggestions.append("Try to show more empathy by acknowledging their feelings")
    
    if clarity_score < 0.6:
        suggestions.append("Use clearer, more specific questions")
    
    if appropriateness_score < 0.6:
        suggestions.append(f"Consider the specific needs of {persona}'s condition")
    
    if overall_score >= 0.8:
        suggestions.append("Great job! Your communication was empathetic and clear")
    
    return {
        "empathy_score": round(empathy_score, 2),
        "clarity_score": round(clarity_score, 2),
        "appropriateness_score": round(appropriateness_score, 2),
        "overall_score": round(overall_score, 2),
        "suggestions": suggestions
    }

