/**
 * TypeScript type definitions for GerontoVoice
 */

export interface Persona {
  id: string;
  name: string;
  age: number;
  condition: string;
  description: string;
}

export interface Language {
  code: string;
  name: string;
  nativeName: string;
}

export interface SimulateRequest {
  user_input: string;
  persona: string;
  language: string;
  session_id?: string;
}

export interface SimulateResponse {
  ai_response: string;
  intent: string;
  confidence_score: number;
  communication_tips: string[];
  session_id: string;
}

export interface FeedbackRequest {
  session_id: string;
  user_input: string;
  persona: string;
  intent: string;
}

export interface FeedbackResponse {
  empathy_score: number;
  clarity_score: number;
  appropriateness_score: number;
  overall_score: number;
  suggestions: string[];
}

export interface ConversationTurn {
  user: string;
  ai: string;
  intent: string;
  confidence: number;
  timestamp: Date;
}

