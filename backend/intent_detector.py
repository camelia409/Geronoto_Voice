"""Enhanced intent detection with anomaly detection for healthcare conversations."""
from typing import Tuple, Dict, List
import re
import logging
from collections import defaultdict, deque
import time

logger = logging.getLogger(__name__)

# Anomaly detection storage
anomaly_patterns = defaultdict(list)
suspicious_patterns = deque(maxlen=1000)

# Intent keywords mapping
INTENT_KEYWORDS = {
    "ask_medication": {
        "en": ["medication", "medicine", "pill", "drug", "prescription", "dose", "tablet"],
        "ta": ["மருந்து", "மாத்திரை", "டோஸ்"],
        "hi": ["दवा", "दवाई", "गोली", "खुराक"]
    },
    "ask_symptoms": {
        "en": ["symptom", "pain", "hurt", "feel", "sick", "unwell", "dizzy", "tired"],
        "ta": ["வலி", "நோய்", "அறிகுறி", "சோர்வு"],
        "hi": ["दर्द", "लक्षण", "बीमार", "थकान"]
    },
    "offer_help": {
        "en": ["help", "assist", "support", "need", "can i", "would you like"],
        "ta": ["உதவி", "உதவலாமா", "தேவையா"],
        "hi": ["मदद", "सहायता", "चाहिए"]
    },
    "ask_doctor": {
        "en": ["doctor", "physician", "appointment", "see doctor", "medical help"],
        "ta": ["மருத்துவர்", "டாக்டர்"],
        "hi": ["डॉक्टर", "चिकित्सक"]
    },
    "ask_routine": {
        "en": ["routine", "daily", "schedule", "when", "time", "morning", "evening"],
        "ta": ["வழக்கம்", "தினசரி", "நேரம்"],
        "hi": ["दिनचर्या", "समय", "कब"]
    },
    "express_concern": {
        "en": ["worry", "concern", "afraid", "scared", "anxious", "nervous"],
        "ta": ["கவலை", "பயம்"],
        "hi": ["चिंता", "डर", "चिंतित"]
    },
    "greeting": {
        "en": ["hello", "hi", "good morning", "good evening", "how are you"],
        "ta": ["வணக்கம்", "நல்லா", "எப்படி"],
        "hi": ["नमस्ते", "हैलो", "कैसे हैं"]
    }
}


def detect_intent(text: str, language: str = "en") -> Tuple[str, float]:
    """
    Detect intent from user input using keyword matching.
    
    Args:
        text: User input text
        language: Language code (en, ta, hi)
    
    Returns:
        Tuple of (intent, confidence_score)
    """
    text_lower = text.lower()
    lang_code = language.split("-")[0]  # Convert en-US to en
    
    intent_scores: Dict[str, int] = {}
    
    # Count keyword matches for each intent
    for intent, keywords_dict in INTENT_KEYWORDS.items():
        keywords = keywords_dict.get(lang_code, keywords_dict["en"])
        matches = sum(1 for keyword in keywords if keyword in text_lower)
        if matches > 0:
            intent_scores[intent] = matches
    
    # If no matches, return general intent
    if not intent_scores:
        return "general_conversation", 0.3
    
    # Get intent with highest score
    best_intent = max(intent_scores, key=intent_scores.get)
    max_score = intent_scores[best_intent]
    
    # Calculate confidence (normalize to 0-1)
    confidence = min(0.5 + (max_score * 0.2), 1.0)
    
    return best_intent, confidence


def get_communication_tips(intent: str, persona: str) -> List[str]:
    """
    Get communication tips based on detected intent and persona.
    
    Args:
        intent: Detected intent
        persona: Patient persona (margaret, robert, eleanor)
    
    Returns:
        List of communication tips
    """
    tips = {
        "ask_medication": [
            "Use simple, clear language",
            "Repeat key information if needed",
            "Confirm understanding",
            "Be patient and reassuring"
        ],
        "ask_symptoms": [
            "Listen actively without interrupting",
            "Show empathy and concern",
            "Ask specific, simple questions",
            "Validate their feelings"
        ],
        "offer_help": [
            "Be respectful and not condescending",
            "Offer specific help rather than vague offers",
            "Maintain dignity and independence",
            "Be patient"
        ],
        "express_concern": [
            "Acknowledge their concerns",
            "Provide reassurance",
            "Use calm, soothing tone",
            "Avoid dismissing their feelings"
        ]
    }
    
    persona_specific = {
        "margaret": ["Speak clearly and slowly", "Be patient with memory issues"],
        "robert": ["Focus on practical health management", "Encourage self-care"],
        "eleanor": ["Acknowledge mobility challenges", "Offer physical assistance carefully"]
    }
    
    base_tips = tips.get(intent, ["Use empathetic communication", "Be patient and respectful"])
    persona_tips = persona_specific.get(persona, [])
    
    return base_tips + persona_tips


def detect_anomalies(text: str, intent: str, confidence: float) -> List[str]:
    """
    Detect potential security anomalies in user input.
    
    Args:
        text: User input text
        intent: Detected intent
        confidence: Confidence score
    
    Returns:
        List of detected anomalies
    """
    anomalies = []
    
    # Check for suspicious patterns
    suspicious_keywords = [
        "hack", "exploit", "inject", "sql", "script", "javascript",
        "admin", "root", "password", "token", "key", "secret",
        "bypass", "crack", "attack", "malware", "virus"
    ]
    
    text_lower = text.lower()
    for keyword in suspicious_keywords:
        if keyword in text_lower:
            anomalies.append(f"suspicious_keyword: {keyword}")
    
    # Check for unusual length patterns
    if len(text) > 500:
        anomalies.append("unusually_long_input")
    
    # Check for repeated characters (potential spam)
    if re.search(r'(.)\1{4,}', text):
        anomalies.append("repeated_characters")
    
    # Check for unusual confidence patterns
    if confidence < 0.1:
        anomalies.append("very_low_confidence")
    
    # Check for rapid-fire requests (basic rate limiting)
    current_time = time.time()
    suspicious_patterns.append(current_time)
    
    # Count requests in last 10 seconds
    recent_requests = [t for t in suspicious_patterns if current_time - t < 10]
    if len(recent_requests) > 20:
        anomalies.append("rapid_fire_requests")
    
    # Check for injection patterns
    injection_patterns = [
        r'<script.*?>',
        r'javascript:',
        r'data:text/html',
        r'vbscript:',
        r'on\w+\s*=',
        r'<iframe',
        r'<object',
        r'<embed'
    ]
    
    for pattern in injection_patterns:
        if re.search(pattern, text_lower):
            anomalies.append(f"injection_pattern: {pattern}")
    
    # Log anomalies
    if anomalies:
        logger.warning(f"Anomalies detected in input: {anomalies}")
    
    return anomalies


def get_risk_level(anomalies: List[str]) -> str:
    """
    Determine risk level based on detected anomalies.
    
    Args:
        anomalies: List of detected anomalies
    
    Returns:
        Risk level: low, medium, high
    """
    if not anomalies:
        return "low"
    
    high_risk_anomalies = [
        "injection_pattern", "suspicious_keyword", "rapid_fire_requests"
    ]
    
    medium_risk_anomalies = [
        "unusually_long_input", "repeated_characters"
    ]
    
    for anomaly in anomalies:
        if any(high_risk in anomaly for high_risk in high_risk_anomalies):
            return "high"
        if any(medium_risk in anomaly for medium_risk in medium_risk_anomalies):
            return "medium"
    
    return "low"


def get_security_tips(anomalies: List[str]) -> List[str]:
    """
    Get security-related communication tips based on anomalies.
    
    Args:
        anomalies: List of detected anomalies
    
    Returns:
        List of security tips
    """
    tips = []
    
    if any("suspicious_keyword" in anomaly for anomaly in anomalies):
        tips.append("Input contains potentially suspicious content")
    
    if any("injection_pattern" in anomaly for anomaly in anomalies):
        tips.append("Input sanitization applied for security")
    
    if any("rapid_fire_requests" in anomaly for anomaly in anomalies):
        tips.append("Rate limiting applied to prevent abuse")
    
    if any("unusually_long_input" in anomaly for anomaly in anomalies):
        tips.append("Input length limited for security")
    
    return tips

