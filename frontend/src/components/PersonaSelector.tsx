/**
 * Persona selector component
 */
import React from 'react';
import { Persona } from '../types';

interface PersonaSelectorProps {
  personas: Persona[];
  selectedPersona: string;
  onPersonaChange: (personaId: string) => void;
  disabled?: boolean;
}

const PersonaSelector: React.FC<PersonaSelectorProps> = ({
  personas,
  selectedPersona,
  onPersonaChange,
  disabled = false,
}) => {
  const getPersonaAvatar = (personaId: string) => {
    switch (personaId) {
      case 'margaret': return '👩‍🦳';
      case 'robert': return '👨‍🦲';
      case 'eleanor': return '👩‍🦽';
      default: return '👤';
    }
  };

  const getPersonaTraits = (personaId: string) => {
    switch (personaId) {
      case 'margaret': return ['Memory Issues', 'Confusion', 'Repetitive Questions'];
      case 'robert': return ['Diabetes Concerns', 'Medication Worries', 'Health Anxiety'];
      case 'eleanor': return ['Mobility Limitations', 'Fall Fear', 'Independence Concerns'];
      default: return [];
    }
  };

  return (
    <div className="persona-selector">
      <h3>Select Patient Persona</h3>
      <div className="persona-cards">
        {personas.map((persona) => (
          <div
            key={persona.id}
            className={`persona-card ${selectedPersona === persona.id ? 'selected' : ''} ${
              disabled ? 'disabled' : ''
            }`}
            onClick={() => !disabled && onPersonaChange(persona.id)}
            role="button"
            tabIndex={disabled ? -1 : 0}
            aria-pressed={selectedPersona === persona.id}
            aria-label={`Select ${persona.name}, ${persona.age} years old, ${persona.condition}`}
            onKeyDown={(e) => {
              if ((e.key === 'Enter' || e.key === ' ') && !disabled) {
                e.preventDefault();
                onPersonaChange(persona.id);
              }
            }}
          >
            <div className="persona-header">
              <div className="persona-avatar">
                {getPersonaAvatar(persona.id)}
              </div>
              <div className="persona-info">
                <h4>{persona.name}</h4>
                <p className="persona-age">Age: {persona.age}</p>
              </div>
            </div>
            <div className="persona-condition">
              {persona.condition}
            </div>
            <p className="persona-description">{persona.description}</p>
            <div className="persona-traits">
              {getPersonaTraits(persona.id).map((trait, index) => (
                <span key={index} className="trait-badge">{trait}</span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PersonaSelector;

