# Contributing to GerontoVoice

Thank you for your interest in contributing to GerontoVoice! This document provides guidelines and information for contributors.

## Development Setup

Follow the main README for setup instructions. For development, you'll need:

1. Python 3.9+ with virtual environment
2. Node.js 18+ with npm
3. Ollama with Mistral model
4. Git for version control

## Project Structure

```
Geronoto_Voice/
├── backend/              # FastAPI backend
│   ├── main.py          # Main API endpoints
│   ├── rag_pipeline.py  # RAG implementation
│   ├── database.py      # SQLite models
│   ├── intent_detector.py
│   ├── feedback_analyzer.py
│   └── scripts/
│       └── prepare_data.py
├── frontend/            # React frontend
│   └── src/
│       ├── components/  # React components
│       ├── services/    # API and speech services
│       └── types/       # TypeScript types
└── docs/               # Documentation
```

## How to Contribute

### 1. Code Contributions

#### Adding New Features
- Create a new branch from `main`
- Implement your feature
- Write tests if applicable
- Update documentation
- Submit a pull request

#### Improving Existing Code
- Follow existing code style
- Add comments for complex logic
- Ensure backward compatibility
- Update relevant documentation

### 2. Data Contributions

#### Adding Medical Data Sources
1. Add source to `backend/scripts/prepare_data.py`
2. Implement data loading function
3. Process and chunk appropriately
4. Add metadata for tracking
5. Document the source in README

#### Improving Multilingual Support
- Add translations to intent keywords
- Provide sample conversations in target language
- Add language-specific medical terminology
- Test with native speakers

### 3. Documentation

- Fix typos and improve clarity
- Add examples and use cases
- Translate documentation
- Create tutorials or guides

## Code Style

### Python (Backend)
- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for functions/classes
- Keep functions focused and small

```python
def function_name(param: str) -> dict:
    """
    Brief description.
    
    Args:
        param: Description
    
    Returns:
        Description
    """
    pass
```

### TypeScript/React (Frontend)
- Use TypeScript for type safety
- Follow React best practices
- Use functional components with hooks
- Keep components small and reusable

```typescript
interface Props {
  value: string;
  onChange: (value: string) => void;
}

const Component: React.FC<Props> = ({ value, onChange }) => {
  // Component logic
};
```

## Testing

### Backend Testing
```bash
cd backend
pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm test
```

### Manual Testing
1. Test all three personas
2. Test all language options
3. Test voice input/output
4. Test edge cases and error scenarios

## Adding New Personas

To add a new patient persona:

1. **Backend** (`rag_pipeline.py`):
```python
PERSONAS = {
    "new_persona": {
        "name": "Name",
        "age": 75,
        "condition": "condition name",
        "characteristics": [
            "Characteristic 1",
            "Characteristic 2"
        ]
    }
}
```

2. **Frontend** (`App.tsx`):
```typescript
const PERSONAS: Persona[] = [
  {
    id: 'new_persona',
    name: 'Name',
    age: 75,
    condition: 'Condition',
    description: 'Brief description'
  }
];
```

3. Add condition-specific data to RAG pipeline

## Adding Intent Types

1. **Add keywords** (`intent_detector.py`):
```python
INTENT_KEYWORDS = {
    "new_intent": {
        "en": ["keyword1", "keyword2"],
        "ta": ["தமிழ் keyword"],
        "hi": ["हिंदी keyword"]
    }
}
```

2. **Add communication tips**:
```python
def get_communication_tips(intent: str, persona: str):
    tips = {
        "new_intent": [
            "Tip 1",
            "Tip 2"
        ]
    }
```

## Improving RAG Quality

### Adding More Context
1. Find reliable medical sources
2. Extract relevant text
3. Add to `prepare_data.py`
4. Chunk appropriately (500-1000 chars)
5. Include proper metadata

### Tuning Retrieval
- Adjust `n_results` in `retrieve_context()`
- Modify chunk size and overlap
- Experiment with different embedding models
- Filter results by relevance score

## Pull Request Process

1. **Before submitting:**
   - Test your changes thoroughly
   - Update documentation
   - Follow code style guidelines
   - Write clear commit messages

2. **PR Description:**
   - Describe what and why
   - List changes made
   - Reference related issues
   - Include screenshots if UI changes

3. **After submitting:**
   - Respond to feedback
   - Make requested changes
   - Keep PR up to date with main branch

## Reporting Issues

When reporting bugs or requesting features:

1. **Search existing issues** first
2. **Use issue templates** if available
3. **Provide details:**
   - Clear description
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - System information
   - Screenshots/logs if relevant

## Security

- Never commit sensitive data
- Don't expose API keys or credentials
- Report security issues privately
- Use environment variables for configuration

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to open an issue for questions or discussions about contributing.

Thank you for contributing to GerontoVoice! 🎉

