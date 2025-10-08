/**
 * Main App component for GerontoVoice
 */
import React, { useState, useEffect } from 'react';
import PersonaSelector from './components/PersonaSelector';
import LanguageSelector from './components/LanguageSelector';
import VoiceSimulator from './components/VoiceSimulator';
import FeedbackDisplay from './components/FeedbackDisplay';
import { apiService } from './services/api';
import { speechService } from './services/speech';
import { Persona, Language, ConversationTurn, FeedbackResponse } from './types';
import './App.css';

// Available personas
const PERSONAS: Persona[] = [
  {
    id: 'margaret',
    name: 'Margaret',
    age: 78,
    condition: 'Mild Dementia',
    description: 'May repeat questions and needs time to process information.',
  },
  {
    id: 'robert',
    name: 'Robert',
    age: 72,
    condition: 'Type 2 Diabetes',
    description: 'Concerned about blood sugar levels and medication management.',
  },
  {
    id: 'eleanor',
    name: 'Eleanor',
    age: 80,
    condition: 'Mobility Issues',
    description: 'Uses a walker and is afraid of falling.',
  },
];

// Available languages with multilingual support
const LANGUAGES: Language[] = [
  { code: 'en-US', name: 'English', nativeName: 'English' },
  { code: 'hi-IN', name: 'Hindi', nativeName: 'हिन्दी' },
  { code: 'ta-IN', name: 'Tamil', nativeName: 'தமிழ்' },
];

function App() {
  // State management
  const [selectedPersona, setSelectedPersona] = useState<string>('margaret');
  const [selectedLanguage, setSelectedLanguage] = useState<string>('en-US');
  const [isSimulationActive, setIsSimulationActive] = useState<boolean>(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [conversationHistory, setConversationHistory] = useState<ConversationTurn[]>([]);
  const [isListening, setIsListening] = useState<boolean>(false);
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [currentIntent, setCurrentIntent] = useState<string | null>(null);
  const [currentConfidence, setCurrentConfidence] = useState<number | null>(null);
  const [communicationTips, setCommunicationTips] = useState<string[]>([]);
  const [feedback, setFeedback] = useState<FeedbackResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Set language for speech service when changed
  useEffect(() => {
    speechService.setLanguage(selectedLanguage);
  }, [selectedLanguage]);

  // Load voices for speech synthesis
  useEffect(() => {
    if (speechService.isSynthesisSupported()) {
      // Load voices
      speechSynthesis.getVoices();
      window.speechSynthesis.onvoiceschanged = () => {
        speechSynthesis.getVoices();
      };
    }
  }, []);

  const handleStartSimulation = () => {
    setIsSimulationActive(true);
    setConversationHistory([]);
    setSessionId(null);
    setFeedback(null);
    setError(null);
    console.log('Simulation started');
  };

  const handleStopSimulation = () => {
    setIsSimulationActive(false);
    speechService.stopListening();
    speechService.stopSpeaking();
    setIsListening(false);
    setIsSpeaking(false);
    console.log('Simulation stopped');
  };

  const handleUserInput = async (userInput: string) => {
    if (!userInput.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      // Call simulate API
      const response = await apiService.simulate({
        user_input: userInput,
        persona: selectedPersona,
        language: selectedLanguage,
        session_id: sessionId || undefined,
      });

      // Update session ID
      if (!sessionId) {
        setSessionId(response.session_id);
      }

      // Update intent and confidence
      setCurrentIntent(response.intent);
      setCurrentConfidence(response.confidence_score);
      setCommunicationTips(response.communication_tips);

      // Add to conversation history
      const newTurn: ConversationTurn = {
        user: userInput,
        ai: response.ai_response,
        intent: response.intent,
        confidence: response.confidence_score,
        timestamp: new Date(),
      };
      setConversationHistory((prev) => [...prev, newTurn]);

      // Speak AI response
      setIsSpeaking(true);
      speechService.speak(
        response.ai_response,
        () => {
          setIsSpeaking(false);
        },
        (error) => {
          console.error('Speech synthesis error:', error);
          setIsSpeaking(false);
        }
      );

      // Get feedback
      try {
        const feedbackResponse = await apiService.getFeedback({
          session_id: response.session_id,
          user_input: userInput,
          persona: selectedPersona,
          intent: response.intent,
        });
        setFeedback(feedbackResponse);
      } catch (err) {
        console.error('Error getting feedback:', err);
      }
    } catch (err: any) {
      console.error('Error in simulation:', err);
      setError(err.message || 'An error occurred during simulation');
    } finally {
      setIsLoading(false);
      setIsListening(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>GerontoVoice</h1>
        <p className="subtitle">AI Voice Simulator for Elder Care Training</p>
      </header>

      <main className="app-main">
        {/* Configuration Section */}
        <div className="config-section">
          <PersonaSelector
            personas={PERSONAS}
            selectedPersona={selectedPersona}
            onPersonaChange={setSelectedPersona}
            disabled={isSimulationActive}
          />

          {/* Language selector hidden when only one language available */}
          {LANGUAGES.length > 1 && (
            <LanguageSelector
              languages={LANGUAGES}
              selectedLanguage={selectedLanguage}
              onLanguageChange={setSelectedLanguage}
              disabled={isSimulationActive}
            />
          )}
        </div>

        {/* Error Display */}
        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Loading Indicator */}
        {isLoading && (
          <div className="loading-indicator">
            <div className="spinner"></div>
            <span>Processing...</span>
          </div>
        )}

        {/* Main Content */}
        <div className="main-content">
          {/* Voice Simulator */}
          <div className="simulator-section">
            <VoiceSimulator
              isActive={isSimulationActive}
              onStart={handleStartSimulation}
              onStop={handleStopSimulation}
              onUserInput={handleUserInput}
              conversationHistory={conversationHistory}
              isListening={isListening}
              isSpeaking={isSpeaking}
              currentLanguage={selectedLanguage}
            />
          </div>

          {/* Feedback Display */}
          {isSimulationActive && (
            <div className="feedback-section">
              <FeedbackDisplay
                feedback={feedback}
                confidenceScore={currentConfidence}
                intent={currentIntent}
                communicationTips={communicationTips}
              />
            </div>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>GerontoVoice - Educational Tool for Healthcare Training</p>
        <p className="privacy-note">
          🔒 Privacy-focused: All processing happens locally
        </p>
      </footer>
    </div>
  );
}

export default App;

