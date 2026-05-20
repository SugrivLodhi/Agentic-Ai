import React from 'react';
import Link from 'next/link';
import { Briefcase, Mail } from 'lucide-react';
import { getInitials } from '@/lib/utils';
import { Card, CardContent } from '@/components/ui/card';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { AIScoreBadge } from '@/components/candidates/ai-score-badge';
import type { SearchResult } from '@/types';

interface SearchResultCardProps {
  result: SearchResult;
  rank: number;
}

export function SearchResultCard({ result, rank }: SearchResultCardProps) {
  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-5">
        <div className="flex items-start gap-4">
          <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-muted text-xs font-bold text-muted-foreground">
            #{rank}
          </div>
          <Avatar className="h-10 w-10 shrink-0">
            <AvatarFallback className="bg-primary/10 text-primary text-sm font-medium">
              {getInitials(result.candidate_name)}
            </AvatarFallback>
          </Avatar>
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2">
              <div>
                <Link
                  href={`/candidates/${result.candidate_id}`}
                  className="font-semibold text-sm hover:text-primary transition-colors"
                >
                  {result.candidate_name}
                </Link>
                {result.current_title && (
                  <p className="text-xs text-muted-foreground">{result.current_title}</p>
                )}
              </div>
              <AIScoreBadge score={Math.round(result.score * 100)} size="sm" />
            </div>

            <div className="flex flex-wrap gap-x-3 gap-y-1 mt-2 text-xs text-muted-foreground">
              <div className="flex items-center gap-1">
                <Mail className="h-3 w-3" />
                <span>{result.email}</span>
              </div>
              {result.experience_years !== undefined && (
                <div className="flex items-center gap-1">
                  <Briefcase className="h-3 w-3" />
                  <span>{result.experience_years}y experience</span>
                </div>
              )}
            </div>

            <div className="mt-3 rounded-md bg-muted/60 p-3">
              <p className="text-xs text-muted-foreground leading-relaxed">
                <span className="font-medium text-foreground">Match reasoning: </span>
                {result.explanation}
              </p>
            </div>

            {result.skills.length > 0 && (
              <div className="flex flex-wrap gap-1.5 mt-3">
                {result.skills.map((skill) => (
                  <span
                    key={skill}
                    className="inline-flex rounded-md bg-secondary px-2 py-0.5 text-xs font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
