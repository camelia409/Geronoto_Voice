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
          >
            <h4>{persona.name}</h4>
            <p className="persona-age">Age: {persona.age}</p>
            <p className="persona-condition">
              <strong>{persona.condition}</strong>
            </p>
            <p className="persona-description">{persona.description}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PersonaSelector;

