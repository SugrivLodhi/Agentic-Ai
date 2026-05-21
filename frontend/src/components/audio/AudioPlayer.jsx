import { useEffect, useRef, useState } from 'react';
import WaveSurfer from 'wavesurfer.js';

export default function AudioPlayer({ url, title = 'Audio Preview' }) {
  const containerRef = useRef(null);
  const wavesurferRef = useRef(null);
  const [playing, setPlaying] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (!containerRef.current || !url) return;

    const ws = WaveSurfer.create({
      container: containerRef.current,
      waveColor: '#4c1d95',
      progressColor: '#a78bfa',
      cursorColor: '#c084fc',
      barWidth: 2,
      barGap: 1,
      barRadius: 2,
      height: 64,
      url,
    });

    ws.on('ready', () => setReady(true));
    ws.on('play', () => setPlaying(true));
    ws.on('pause', () => setPlaying(false));
    ws.on('finish', () => setPlaying(false));

    wavesurferRef.current = ws;

    return () => {
      ws.destroy();
      wavesurferRef.current = null;
    };
  }, [url]);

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
      <div ref={containerRef} className="rounded-lg overflow-hidden" />
    </div>
  );
}
