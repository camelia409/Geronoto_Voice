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
      this.recognition.lang = this.currentLanguage;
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
   * Set language for recognition and synthesis
   */
  setLanguage(language: string): void {
    this.currentLanguage = language;
    if (this.recognition) {
      this.recognition.lang = language;
    }
    console.log(`Language set to: ${language}`);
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

    // Set language for recognition
    this.recognition.lang = this.currentLanguage;
    
    console.log('Speech Recognition Language SET TO:', this.recognition.lang);

    this.recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      console.log(`Voice Input Transcript (${this.currentLanguage}):`, transcript);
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
   * Speak text using text-to-speech with multilingual support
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
    utterance.lang = this.currentLanguage;
    utterance.rate = 0.9; // Slightly slower for better understanding
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    // Find appropriate voice for the language
    const voices = this.synthesis.getVoices();
    const targetVoice = voices.find(v => 
      v.lang === this.currentLanguage || 
      v.lang.startsWith(this.currentLanguage.split('-')[0])
    );
    if (targetVoice) {
      utterance.voice = targetVoice;
      console.log(`Using voice: ${targetVoice.name} (${targetVoice.lang})`);
    } else {
      console.warn(`No voice found for language: ${this.currentLanguage}`);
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

