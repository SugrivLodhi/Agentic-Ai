'use client';

import React from 'react';
import Link from 'next/link';
import { Mail, MapPin, Briefcase } from 'lucide-react';
import { getInitials, getStatusColor, capitalize } from '@/lib/utils';
import { Card, CardContent } from '@/components/ui/card';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { AIScoreBadge } from './ai-score-badge';
import type { Candidate } from '@/types';

interface CandidateCardProps {
  candidate: Candidate;
}

export function CandidateCard({ candidate }: CandidateCardProps) {
  const fullName = `${candidate.first_name} ${candidate.last_name}`;

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-5">
        <div className="flex items-start gap-4">
          <Avatar className="h-11 w-11 shrink-0">
            <AvatarFallback className="text-sm font-medium bg-primary/10 text-primary">
              {getInitials(fullName)}
            </AvatarFallback>
          </Avatar>

          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2">
              <div>
                <Link
                  href={`/candidates/${candidate.id}`}
                  className="font-semibold text-sm hover:text-primary transition-colors"
                >
                  {fullName}
                </Link>
                {candidate.current_title && (
                  <p className="text-xs text-muted-foreground mt-0.5">{candidate.current_title}</p>
                )}
              </div>
              {candidate.ai_score !== undefined && candidate.ai_score !== null && (
                <AIScoreBadge score={candidate.ai_score} size="sm" />
              )}
            </div>

            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-2 text-xs text-muted-foreground">
              <div className="flex items-center gap-1">
                <Mail className="h-3 w-3" />
                <span className="truncate max-w-[140px]">{candidate.email}</span>
              </div>
              {candidate.location && (
                <div className="flex items-center gap-1">
                  <MapPin className="h-3 w-3" />
                  <span>{candidate.location}</span>
                </div>
              )}
              {candidate.experience_years !== undefined && (
                <div className="flex items-center gap-1">
                  <Briefcase className="h-3 w-3" />
                  <span>{candidate.experience_years}y exp</span>
                </div>
              )}
            </div>

            <div className="flex items-center gap-2 mt-3">
              <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${getStatusColor(candidate.status)}`}>
                {capitalize(candidate.status)}
              </span>
              {candidate.skills.slice(0, 3).map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center rounded-md bg-muted px-2 py-0.5 text-xs"
                >
                  {skill}
                </span>
              ))}
              {candidate.skills.length > 3 && (
                <span className="text-xs text-muted-foreground">+{candidate.skills.length - 3}</span>
              )}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
