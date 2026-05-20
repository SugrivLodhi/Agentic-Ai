'use client';

import React from 'react';
import { getInitials, getStatusColor, capitalize } from '@/lib/utils';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { CANDIDATE_STATUS_OPTIONS } from '@/lib/constants';
import { AIScoreBadge } from './ai-score-badge';
import type { Candidate, CandidateStatus } from '@/types';

interface StatusPipelineProps {
  candidates: Candidate[];
  onStatusChange?: (candidateId: string, status: CandidateStatus) => void;
}

export function StatusPipeline({ candidates, onStatusChange }: StatusPipelineProps) {
  const grouped = CANDIDATE_STATUS_OPTIONS.reduce<Record<CandidateStatus, Candidate[]>>(
    (acc, opt) => {
      acc[opt.value] = candidates.filter((c) => c.status === opt.value);
      return acc;
    },
    {} as Record<CandidateStatus, Candidate[]>,
  );

  return (
    <div className="flex gap-4 overflow-x-auto pb-4">
      {CANDIDATE_STATUS_OPTIONS.map((col) => (
        <div key={col.value} className="flex-shrink-0 w-64">
          <div className="flex items-center gap-2 mb-3">
            <div className="h-3 w-3 rounded-full" style={{ backgroundColor: col.color }} />
            <span className="text-sm font-medium">{col.label}</span>
            <span className="ml-auto text-xs text-muted-foreground bg-muted rounded-full px-2 py-0.5">
              {grouped[col.value].length}
            </span>
          </div>

          <div className="space-y-2 min-h-[100px]">
            {grouped[col.value].map((candidate) => {
              const fullName = `${candidate.first_name} ${candidate.last_name}`;
              return (
                <div
                  key={candidate.id}
                  draggable
                  onDragStart={(e) => {
                    e.dataTransfer.setData('candidateId', candidate.id);
                    e.dataTransfer.setData('fromStatus', candidate.status);
                  }}
                  className="rounded-lg border bg-card p-3 cursor-grab active:cursor-grabbing hover:shadow-sm transition-shadow"
                >
                  <div className="flex items-start gap-2">
                    <Avatar className="h-7 w-7 shrink-0">
                      <AvatarFallback className="text-[10px]">{getInitials(fullName)}</AvatarFallback>
                    </Avatar>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{fullName}</p>
                      {candidate.current_title && (
                        <p className="text-xs text-muted-foreground truncate">
                          {candidate.current_title}
                        </p>
                      )}
                    </div>
                    {candidate.ai_score !== undefined && candidate.ai_score !== null && (
                      <AIScoreBadge score={candidate.ai_score} size="sm" />
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Drop zone */}
          <div
            className="mt-2 rounded-lg border-2 border-dashed border-muted h-10 flex items-center justify-center text-xs text-muted-foreground opacity-0 hover:opacity-100 transition-opacity"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              const candidateId = e.dataTransfer.getData('candidateId');
              if (candidateId && onStatusChange) {
                onStatusChange(candidateId, col.value);
              }
            }}
          >
            Drop here
          </div>
        </div>
      ))}
    </div>
  );
}
