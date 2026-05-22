import { useEffect, useRef, useState } from 'react';
import WaveSurfer from 'wavesurfer.js';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const LOCAL_AUDIO = '/audio/sample.mp3';

/** Resolve audio URL — proxy blocked external URLs through backend static files. */
function resolveAudioUrl(url) {
  if (!url) return LOCAL_AUDIO;
  // Use same-origin audio to avoid CORS (SoundHelix, backend static, etc.)
  if (url.includes('soundhelix.com') || url.includes('/static/audio/')) {
    return LOCAL_AUDIO;
  }
  return url;
}

export default function AudioPlayer({ url, title = 'Audio Preview' }) {
  const containerRef = useRef(null);
  const wavesurferRef = useRef(null);
  const [playing, setPlaying] = useState(false);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState(null);
  const audioUrl = resolveAudioUrl(url);

  useEffect(() => {
    if (!containerRef.current) return;

    setReady(false);
    setError(null);

    const ws = WaveSurfer.create({
      container: containerRef.current,
      waveColor: '#4c1d95',
      progressColor: '#a78bfa',
      cursorColor: '#c084fc',
      barWidth: 2,
      barGap: 1,
      barRadius: 2,
      height: 64,
      url: audioUrl,
    });

    ws.on('ready', () => setReady(true));
    ws.on('play', () => setPlaying(true));
    ws.on('pause', () => setPlaying(false));
    ws.on('finish', () => setPlaying(false));
    ws.on('error', () => setError('Could not load audio preview.'));

    wavesurferRef.current = ws;

    return () => {
      ws.destroy();
      wavesurferRef.current = null;
    };
  }, [audioUrl]);

  const togglePlay = () => {
    wavesurferRef.current?.playPause();
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-3">
        <h4 className="font-display font-semibold">{title}</h4>
        <button
          onClick={togglePlay}
          disabled={!ready}
          className="btn-primary text-sm py-1.5 px-4 disabled:opacity-50"
        >
          {playing ? 'Pause' : 'Play'}
        </button>
      </div>
      {error && <p className="text-sm text-red-400 mb-2">{error}</p>}
      <div ref={containerRef} className="rounded-lg overflow-hidden" />
    </div>
  );
}
