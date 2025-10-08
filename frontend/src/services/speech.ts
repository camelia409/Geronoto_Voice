/**
 * Web Speech API wrapper for speech-to-text and text-to-speech
 */

// Check if Web Speech API is supported
const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
const SpeechSynthesis = window.speechSynthesis;

export class SpeechService {
  private recognition: any = null;
  private synthesis: typeof SpeechSynthesis;
  private currentLanguage: string = 'en-US';

  constructor() {
    if (SpeechRecognition) {
      this.recognition = new SpeechRecognition();
      this.recognition.continuous = false;
      this.recognition.interimResults = false;
      // FORCE English language only
      this.recognition.lang = 'en-US';
    }
    this.synthesis = SpeechSynthesis;
  }

  /**
   * Check if speech recognition is supported
   */
  isRecognitionSupported(): boolean {
    return !!SpeechRecognition;
  }

  /**
   * Check if speech synthesis is supported
   */
  isSynthesisSupported(): boolean {
    return !!SpeechSynthesis;
  }

  /**
   * Set language for recognition and synthesis (LOCKED to English)
   */
  setLanguage(language: string): void {
    // Force English only - ignore other language settings
    this.currentLanguage = 'en-US';
    if (this.recognition) {
      this.recognition.lang = 'en-US';
    }
  }

  /**
   * Start listening for speech input (ENGLISH ONLY)
   */
  startListening(
    onResult: (transcript: string) => void,
    onError?: (error: string) => void
  ): void {
    if (!this.recognition) {
      onError?.('Speech recognition not supported');
      return;
    }

    // FORCE English language - do not use currentLanguage
    this.recognition.lang = 'en-US';
    
    console.log('Speech Recognition Language SET TO:', this.recognition.lang);

    this.recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      console.log('Voice Input Transcript (should be English):', transcript);
      onResult(transcript);
    };

    this.recognition.onerror = (event: any) => {
      console.error('Speech recognition error:', event.error);
      onError?.(event.error);
    };

    this.recognition.onend = () => {
      console.log('Speech recognition ended');
    };

    try {
      this.recognition.start();
    } catch (error) {
      console.error('Error starting recognition:', error);
      onError?.('Failed to start speech recognition');
    }
  }

  /**
   * Stop listening
   */
  stopListening(): void {
    if (this.recognition) {
      try {
        this.recognition.stop();
      } catch (error) {
        console.error('Error stopping recognition:', error);
      }
    }
  }

  /**
   * Speak text using text-to-speech (ENGLISH ONLY)
   */
  speak(
    text: string,
    onEnd?: () => void,
    onError?: (error: string) => void
  ): void {
    if (!this.synthesis) {
      onError?.('Speech synthesis not supported');
      return;
    }

    // Cancel any ongoing speech
    this.synthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    // FORCE English language
    utterance.lang = 'en-US';
    utterance.rate = 0.9; // Slightly slower for better understanding
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    // Find English voice only
    const voices = this.synthesis.getVoices();
    const englishVoice = voices.find(v => 
      v.lang === 'en-US' || 
      v.lang === 'en-GB' || 
      v.lang.startsWith('en')
    );
    if (englishVoice) {
      utterance.voice = englishVoice;
    }

    utterance.onend = () => {
      console.log('Speech synthesis finished');
      onEnd?.();
    };

    utterance.onerror = (event: any) => {
      console.error('Speech synthesis error:', event);
      onError?.(event.error);
    };

    this.synthesis.speak(utterance);
  }

  /**
   * Stop speaking
   */
  stopSpeaking(): void {
    if (this.synthesis) {
      this.synthesis.cancel();
    }
  }

  /**
   * Get available voices
   */
  getVoices(): SpeechSynthesisVoice[] {
    return this.synthesis ? this.synthesis.getVoices() : [];
  }
}

// Export singleton instance
export const speechService = new SpeechService();
export default speechService;

