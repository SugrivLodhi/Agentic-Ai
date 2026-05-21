import { useState, useRef, useEffect } from 'react';

export default function VoiceSearch({ onResult, className = '' }) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(true);
  const recognitionRef = useRef(null);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-IN';

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      onResult?.(transcript);
      setListening(false);
    };

    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);

    recognitionRef.current = recognition;
  }, [onResult]);

  const startListening = () => {
    if (!recognitionRef.current) return;
    setListening(true);
    recognitionRef.current.start();
  };

  if (!supported) return null;

  return (
    <button
      type="button"
      onClick={startListening}
      disabled={listening}
      className={`btn-secondary flex items-center gap-2 ${listening ? 'animate-pulse border-neon-pink' : ''} ${className}`}
      aria-label="Voice search"
    >
      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path
          fillRule="evenodd"
          d="M7 4a3 3 0 016 0v4a3 3 0 11-6 0V4zm4 10.93a7.001 7.001 0 01-7.414 0 .75.75 0 01.414-1.414 5.5 5.5 0 007.172 0 .75.75 0 01.828 1.414zM10 18a8 8 0 100-16 8 8 0 000 16z"
          clipRule="evenodd"
        />
      </svg>
      {listening ? 'Listening...' : 'Voice'}
    </button>
  );
}
