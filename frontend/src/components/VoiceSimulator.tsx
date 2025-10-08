/**
 * Voice simulator component with conversation interface
 */
import React, { useState, useRef, useEffect } from 'react';
import { ConversationTurn } from '../types';
import { speechService } from '../services/speech';

interface VoiceSimulatorProps {
  isActive: boolean;
  onStart: () => void;
  onStop: () => void;
  onUserInput: (input: string) => void;
  conversationHistory: ConversationTurn[];
  isListening: boolean;
  isSpeaking: boolean;
  currentLanguage: string;
}

const VoiceSimulator: React.FC<VoiceSimulatorProps> = ({
  isActive,
  onStart,
  onStop,
  onUserInput,
  conversationHistory,
  isListening,
  isSpeaking,
  currentLanguage,
}) => {
  const [textInput, setTextInput] = useState('');
  const conversationEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    conversationEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversationHistory]);

  const handleTextSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (textInput.trim() && isActive) {
      onUserInput(textInput.trim());
      setTextInput('');
    }
  };

  const handleVoiceInput = () => {
    if (!speechService.isRecognitionSupported()) {
      alert('Speech recognition is not supported in your browser. Please use Chrome or Edge.');
      return;
    }

    speechService.startListening(
      (transcript) => {
        console.log('Voice input:', transcript);
        onUserInput(transcript);
      },
      (error) => {
        console.error('Speech recognition error:', error);
        alert(`Speech recognition error: ${error}`);
      }
    );
  };

  const formatTime = (date: Date): string => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="voice-simulator">
      <div className="simulator-header">
        <h3>Voice Simulation</h3>
        <div className="simulator-controls">
          {!isActive ? (
            <button className="btn btn-primary" onClick={onStart}>
              Start Simulation
            </button>
          ) : (
            <button className="btn btn-danger" onClick={onStop}>
              Stop Simulation
            </button>
          )}
        </div>
      </div>

      {isActive && (
        <>
          <div className="conversation-history">
            {conversationHistory.length === 0 ? (
              <div className="empty-state">
                <p>Start the conversation by speaking or typing your message.</p>
              </div>
            ) : (
              <>
                {conversationHistory.map((turn, index) => (
                  <div key={index} className="conversation-turn">
                    <div className="message user-message">
                      <div className="message-header">
                        <strong>You</strong>
                        <span className="timestamp">{formatTime(turn.timestamp)}</span>
                      </div>
                      <p>{turn.user}</p>
                    </div>
                    <div className="message ai-message">
                      <div className="message-header">
                        <strong>Patient</strong>
                        <span className="timestamp">{formatTime(turn.timestamp)}</span>
                      </div>
                      <p>{turn.ai}</p>
                      <div className="message-meta">
                        <span className="intent-badge">{turn.intent.replace('_', ' ')}</span>
                        <span className="confidence-badge">
                          {(turn.confidence * 100).toFixed(0)}% confidence
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
                <div ref={conversationEndRef} />
              </>
            )}
          </div>

          <div className="input-area">
            {/* Status indicators */}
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

            {/* Input form */}
            <form onSubmit={handleTextSubmit} className="input-form">
              <input
                type="text"
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder="Type your message or use voice input..."
                className="text-input"
                disabled={!isActive || isListening || isSpeaking}
              />
              <button
                type="button"
                className="btn btn-voice"
                onClick={handleVoiceInput}
                disabled={!isActive || isListening || isSpeaking}
                title="Voice input"
              >
                🎤
              </button>
              <button
                type="submit"
                className="btn btn-send"
                disabled={!isActive || !textInput.trim() || isListening || isSpeaking}
              >
                Send
              </button>
            </form>
          </div>
        </>
      )}
    </div>
  );
};

export default VoiceSimulator;

