/**
 * Feedback display component
 */
import React from 'react';
import { FeedbackResponse } from '../types';

interface FeedbackDisplayProps {
  feedback: FeedbackResponse | null;
  confidenceScore: number | null;
  intent: string | null;
  communicationTips: string[];
}

const FeedbackDisplay: React.FC<FeedbackDisplayProps> = ({
  feedback,
  confidenceScore,
  intent,
  communicationTips,
}) => {
  const getScoreColor = (score: number): string => {
    if (score >= 0.8) return '#4caf50'; // Green
    if (score >= 0.6) return '#ff9800'; // Orange
    return '#f44336'; // Red
  };

  const formatIntent = (intent: string): string => {
    return intent
      .split('_')
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  return (
    <div className="feedback-display">
      <h3>Real-time Feedback</h3>

      {/* Intent Detection */}
      {intent && (
        <div className="feedback-section">
          <h4>Detected Intent</h4>
          <p className="intent-tag">{formatIntent(intent)}</p>
          {confidenceScore !== null && (
            <div className="confidence-bar">
              <label>Confidence: {(confidenceScore * 100).toFixed(0)}%</label>
              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{
                    width: `${confidenceScore * 100}%`,
                    backgroundColor: getScoreColor(confidenceScore),
                  }}
                ></div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Communication Tips */}
      {communicationTips.length > 0 && (
        <div className="feedback-section">
          <h4>Communication Tips</h4>
          <ul className="tips-list">
            {communicationTips.map((tip, index) => (
              <li key={index}>{tip}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Skill Scores */}
      {feedback && (
        <div className="feedback-section">
          <h4>Communication Skills</h4>
          
          <div className="score-item">
            <label>Empathy</label>
            <div className="score-bar">
              <div
                className="score-fill"
                style={{
                  width: `${feedback.empathy_score * 100}%`,
                  backgroundColor: getScoreColor(feedback.empathy_score),
                }}
              ></div>
              <span className="score-value">{(feedback.empathy_score * 100).toFixed(0)}%</span>
            </div>
          </div>

          <div className="score-item">
            <label>Clarity</label>
            <div className="score-bar">
              <div
                className="score-fill"
                style={{
                  width: `${feedback.clarity_score * 100}%`,
                  backgroundColor: getScoreColor(feedback.clarity_score),
                }}
              ></div>
              <span className="score-value">{(feedback.clarity_score * 100).toFixed(0)}%</span>
            </div>
          </div>

          <div className="score-item">
            <label>Appropriateness</label>
            <div className="score-bar">
              <div
                className="score-fill"
                style={{
                  width: `${feedback.appropriateness_score * 100}%`,
                  backgroundColor: getScoreColor(feedback.appropriateness_score),
                }}
              ></div>
              <span className="score-value">{(feedback.appropriateness_score * 100).toFixed(0)}%</span>
            </div>
          </div>

          <div className="score-item overall">
            <label>Overall Score</label>
            <div className="score-bar">
              <div
                className="score-fill"
                style={{
                  width: `${feedback.overall_score * 100}%`,
                  backgroundColor: getScoreColor(feedback.overall_score),
                }}
              ></div>
              <span className="score-value">{(feedback.overall_score * 100).toFixed(0)}%</span>
            </div>
          </div>

          {/* Suggestions */}
          {feedback.suggestions.length > 0 && (
            <div className="suggestions">
              <h5>Suggestions:</h5>
              <ul>
                {feedback.suggestions.map((suggestion, index) => (
                  <li key={index}>{suggestion}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default FeedbackDisplay;

