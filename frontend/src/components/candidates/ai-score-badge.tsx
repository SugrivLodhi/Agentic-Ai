import React from 'react';
import { scoreToRingColor, scoreToColor } from '@/lib/utils';
import { cn } from '@/lib/utils';

interface AIScoreBadgeProps {
  score: number;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export function AIScoreBadge({ score, size = 'md', className }: AIScoreBadgeProps) {
  const roundedScore = Math.round(score);
  const color = scoreToRingColor(roundedScore);
  const radius = size === 'sm' ? 14 : size === 'lg' ? 24 : 18;
  const stroke = size === 'sm' ? 3 : 4;
  const svgSize = (radius + stroke) * 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (roundedScore / 100) * circumference;

  const textSize = size === 'sm' ? 'text-[10px]' : size === 'lg' ? 'text-base' : 'text-xs';
  const containerSize = size === 'sm' ? 'h-10 w-10' : size === 'lg' ? 'h-16 w-16' : 'h-12 w-12';

  return (
    <div className={cn('relative flex items-center justify-center', containerSize, className)}>
      <svg
        width={svgSize}
        height={svgSize}
        viewBox={`0 0 ${svgSize} ${svgSize}`}
        className="-rotate-90 absolute inset-0"
      >
        <circle
          cx={svgSize / 2}
          cy={svgSize / 2}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={stroke}
          className="text-muted"
        />
        <circle
          cx={svgSize / 2}
          cy={svgSize / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
        />
      </svg>
      <span className={cn('font-bold', textSize, scoreToColor(roundedScore))}>
        {roundedScore}
      </span>
    </div>
  );
}
