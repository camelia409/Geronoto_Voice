/**
 * Main App component for GerontoVoice - 2-Page Design
 */
import { useState, useEffect } from 'react';
import PersonaSelector from './components/PersonaSelector';
import LanguageSelector from './components/LanguageSelector';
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
  const [currentPage, setCurrentPage] = useState<'setup' | 'conversation'>('setup');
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
    setCurrentPage('conversation');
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

  const handleBackToSetup = () => {
    handleStopSimulation();
    setCurrentPage('setup');
  };

  const handleUserInput = async (userInput: string) => {
    if (!userInput.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await apiService.simulate({
        user_input: userInput,
        persona: selectedPersona,
        language: selectedLanguage,
        session_id: sessionId || undefined,
      });

      if (!sessionId) {
        setSessionId(response.session_id);
      }

      setCurrentIntent(response.intent);
      setCurrentConfidence(response.confidence_score);
      setCommunicationTips(response.communication_tips);

      const newTurn: ConversationTurn = {
        user: userInput,
        ai: response.ai_response,
        intent: response.intent,
        confidence: response.confidence_score,
        timestamp: new Date(),
      };
      setConversationHistory((prev) => [...prev, newTurn]);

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

  const selectedPersonaData = PERSONAS.find(p => p.id === selectedPersona);
  const selectedLanguageData = LANGUAGES.find(l => l.code === selectedLanguage);

  return (
    <div className="app" data-page={currentPage}>
      <header className="app-header">
        <div className="header-content">
          <div className="header-brand">
            <div className="header-logo">🎙️</div>
            <div className="header-text">
              <h1>GerontoVoice</h1>
              <p className="subtitle">AI Voice Simulator for Elder Care Training</p>
            </div>
          </div>
          <div className="header-controls">
            {currentPage === 'conversation' && (
              <div className="header-status">
                <span className="status-dot"></span>
                <span>Session Active</span>
              </div>
            )}
            <div className="security-badge">🔒 Local Processing</div>
          </div>
        </div>
      </header>

      {/* PAGE 1: SETUP / CONFIGURATION */}
      {currentPage === 'setup' && (
        <main className="setup-page">
          <div className="setup-container">
            <div className="setup-welcome">
              <div className="welcome-icon">👋</div>
              <h2>Welcome to GerontoVoice</h2>
              <p>Configure your training session to practice empathetic communication with elderly patients</p>
            </div>

            <div className="setup-content">
              <div className="setup-section">
                <PersonaSelector
                  personas={PERSONAS}
                  selectedPersona={selectedPersona}
                  onPersonaChange={setSelectedPersona}
                  disabled={false}
                />
              </div>

              {LANGUAGES.length > 1 && (
                <div className="setup-section">
                  <LanguageSelector
                    languages={LANGUAGES}
                    selectedLanguage={selectedLanguage}
                    onLanguageChange={setSelectedLanguage}
                    disabled={false}
                  />
                </div>
              )}

              <div className="setup-section">
                <div className="security-features">
                  <h3>🔒 Privacy & Security</h3>
                  <div className="feature-grid">
                    <div className="feature-item">
                      <div className="feature-icon">🛡️</div>
                      <div className="feature-text">
                        <strong>Encrypted</strong>
                        <span>All data is encrypted locally</span>
                      </div>
                    </div>
                    <div className="feature-item">
                      <div className="feature-icon">📴</div>
                      <div className="feature-text">
                        <strong>Offline</strong>
                        <span>Works without internet</span>
                      </div>
                    </div>
                    <div className="feature-item">
                      <div className="feature-icon">🔐</div>
                      <div className="feature-text">
                        <strong>Private</strong>
                        <span>No data leaves your device</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="setup-actions">
                <button 
                  className="btn btn-primary btn-large"
                  onClick={handleStartSimulation}
                >
                  <span>Start Training Session</span>
                  <span className="btn-arrow">→</span>
                </button>
                <p className="setup-hint">
                  You'll practice voice conversations with <strong>{selectedPersonaData?.name}</strong> in <strong>{selectedLanguageData?.name}</strong>
                </p>
              </div>
            </div>
          </div>
        </main>
      )}

      {/* PAGE 2: CONVERSATION INTERFACE */}
      {currentPage === 'conversation' && (
        <main className="conversation-page">
          <div className="conversation-layout">
            {/* Left: Chat Interface */}
            <div className="conversation-main">
              <div className="conversation-header">
                <div className="conversation-info">
                  <div className="persona-badge">
                    <span className="persona-avatar-small">
                      {selectedPersona === 'margaret' ? '👩‍🦳' : selectedPersona === 'robert' ? '👨‍🦲' : '👩‍🦽'}
                    </span>
                    <div>
                      <strong>{selectedPersonaData?.name}</strong>
                      <span className="persona-condition-small">{selectedPersonaData?.condition}</span>
                    </div>
                  </div>
                  <button className="btn btn-secondary btn-back" onClick={handleBackToSetup}>
                    ← Back to Setup
                  </button>
                </div>
              </div>

              {error && (
                <div className="error-message">
                  <strong>Error:</strong> {error}
                </div>
              )}

              {isLoading && (
                <div className="loading-indicator">
                  <div className="spinner"></div>
                  <span>Processing...</span>
                </div>
              )}

              <div className="chat-messages">
                {conversationHistory.length === 0 ? (
                  <div className="empty-chat">
                    <p>Start the conversation by speaking or typing your message.</p>
                  </div>
                ) : (
                  <>
                    {conversationHistory.map((turn, index) => (
                      <div key={index} className="message-bubble">
                        <div className="message-user">
                          <div className="message-content">
                            <p className="message-text">{turn.user}</p>
                            <div className="message-meta">
                              <span className="message-timestamp">
                                {turn.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                              </span>
                            </div>
                          </div>
                        </div>
                        <div className="message-ai">
                          <div className="message-content">
                            <p className="message-text">{turn.ai}</p>
                            <div className="message-meta">
                              <span className="message-timestamp">
                                {turn.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                              </span>
                              <span className="message-intent">{turn.intent.replace('_', ' ')}</span>
                              <span className="message-confidence">
                                {(turn.confidence * 100).toFixed(0)}% confidence
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </>
                )}
              </div>

              {isSimulationActive && (
                <div className="chat-input">
                  <div className="status-indicators">
                    {isListening && (
                      <span className="status-badge listening">
                        🎤 Listening...
                      </span>
                    )}
                    {isSpeaking && (
                      <span className="status-badge speaking">
                        🔊 Speaking...
                      </span>
                    )}
                  </div>

                  <form 
                    onSubmit={(e) => {
                      e.preventDefault();
                      const input = e.currentTarget.textInput.value;
                      if (input.trim()) {
                        handleUserInput(input.trim());
                        e.currentTarget.textInput.value = '';
                      }
                    }} 
                    className="input-form"
                  >
                    <input
                      name="textInput"
                      type="text"
                      placeholder="Type your message or use voice input..."
                      className="text-input"
                      disabled={isListening || isSpeaking}
                    />
                    <button
                      type="button"
                      className="btn btn-voice"
                      onClick={() => {
                        if (!speechService.isRecognitionSupported()) {
                          alert('Speech recognition is not supported in your browser. Please use Chrome or Edge.');
                          return;
                        }
                        speechService.startListening(
                          (transcript) => {
                            handleUserInput(transcript);
                          },
                          (error) => {
                            console.error('Speech recognition error:', error);
                            alert(`Speech recognition error: ${error}`);
                          }
                        );
                      }}
                      disabled={isListening || isSpeaking}
                      title="Voice input"
                    >
                      🎤
                    </button>
                    <button
                      type="submit"
                      className="btn btn-send"
                      disabled={isListening || isSpeaking}
                    >
                      Send
                    </button>
                  </form>
                </div>
              )}
            </div>

            {/* Right: Feedback Panel */}
            <div className="conversation-sidebar">
              <div className="feedback-display">
                <div className="feedback-header">
                  <h3 className="feedback-title">Real-time Feedback</h3>
                </div>

                {currentIntent && (
                  <div className="feedback-section">
                    <h4>Detected Intent</h4>
                    <div className="intent-display">{currentIntent.replace('_', ' ')}</div>
                  </div>
                )}

                {currentConfidence !== null && (
                  <div className="feedback-section">
                    <h4>Confidence Score</h4>
                    <div className="confidence-meter">
                      <div className="confidence-label">
                        <span>Confidence</span>
                        <span>{(currentConfidence * 100).toFixed(0)}%</span>
                      </div>
                      <div className="confidence-bar">
                        <div 
                          className="confidence-fill" 
                          style={{ width: `${currentConfidence * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                )}

                {feedback && (
                  <div className="feedback-section">
                    <h4>Skill Analysis</h4>
                    <div className="skill-scores">
                      {feedback.empathy_score !== undefined && (
                        <div className="skill-item">
                          <span className="skill-name">Empathy</span>
                          <span className="skill-score">{feedback.empathy_score.toFixed(1)}</span>
                        </div>
                      )}
                      {feedback.overall_score !== undefined && (
                        <div className="skill-item">
                          <span className="skill-name">Overall</span>
                          <span className="skill-score">{feedback.overall_score.toFixed(1)}</span>
                        </div>
                      )}
                      {!feedback.empathy_score && !feedback.overall_score && (
                        <div className="skill-item">
                          <span className="skill-name">Analyzing...</span>
                          <span className="skill-score">-</span>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {communicationTips.length > 0 && (
                  <div className="communication-tips">
                    <div className="tips-header">Communication Tips</div>
                    <ul className="tips-list">
                      {communicationTips.map((tip, index) => (
                        <li key={index}>{tip}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          </div>
        </main>
      )}

      <footer className="app-footer">
        <p>GerontoVoice - Educational Tool for Healthcare Training</p>
        <p className="privacy-note">
          🛡️ Privacy-focused: All processing happens locally
        </p>
      </footer>
    </div>
  );
}

export default App;
