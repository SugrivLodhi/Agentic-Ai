import { useState } from 'react';

const CATEGORY_PLACEHOLDERS = {
  guitars: '🎸',
  keyboards: '🎹',
  drums: '🥁',
  strings: '🎻',
  studio: '🎙️',
  'indian-classical': '🪕',
};

export default function ProductImage({
  src,
  alt,
  category,
  className = 'w-full h-full object-cover',
  loading = 'lazy',
}) {
  const [failed, setFailed] = useState(false);
  const emoji = CATEGORY_PLACEHOLDERS[category] || '🎵';

  if (!src || failed) {
    return (
      <div className={`flex items-center justify-center bg-surface-elevated ${className}`}>
        <span className="text-4xl opacity-80" aria-hidden="true">
          {emoji}
        </span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      className={className}
      loading={loading}
      onError={() => setFailed(true)}
    />
  );
}
