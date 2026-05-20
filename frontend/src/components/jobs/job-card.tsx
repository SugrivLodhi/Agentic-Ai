'use client';

import React from 'react';
import Link from 'next/link';
import { MapPin, Users, Clock, MoreHorizontal, Pencil, Trash2, Play, Pause } from 'lucide-react';
import { formatRelativeTime, formatJobType } from '@/lib/utils';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { JobStatusBadge } from './job-status-badge';
import type { Job } from '@/types';

interface JobCardProps {
  job: Job;
  onDelete?: (jobId: string) => void;
  onStatusChange?: (jobId: string, status: Job['status']) => void;
}

export function JobCard({ job, onDelete, onStatusChange }: JobCardProps) {
  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-5">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <JobStatusBadge status={job.status} />
              <span className="text-xs text-muted-foreground">{formatJobType(job.job_type)}</span>
            </div>
            <Link
              href={`/jobs/${job.id}`}
              className="text-base font-semibold hover:text-primary transition-colors line-clamp-1"
            >
              {job.title}
            </Link>
            {job.department && (
              <p className="text-sm text-muted-foreground mt-0.5">{job.department}</p>
            )}
          </div>

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon" className="h-8 w-8 shrink-0">
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem asChild>
                <Link href={`/jobs/${job.id}`}>
                  <Pencil className="mr-2 h-4 w-4" /> Edit Job
                </Link>
              </DropdownMenuItem>
              {job.status === 'active' ? (
                <DropdownMenuItem onClick={() => onStatusChange?.(job.id, 'paused')}>
                  <Pause className="mr-2 h-4 w-4" /> Pause
                </DropdownMenuItem>
              ) : job.status === 'draft' || job.status === 'paused' ? (
                <DropdownMenuItem onClick={() => onStatusChange?.(job.id, 'active')}>
                  <Play className="mr-2 h-4 w-4" /> Activate
                </DropdownMenuItem>
              ) : null}
              <DropdownMenuSeparator />
              <DropdownMenuItem
                className="text-destructive"
                onClick={() => onDelete?.(job.id)}
              >
                <Trash2 className="mr-2 h-4 w-4" /> Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>

        <div className="flex items-center gap-4 mt-4 text-xs text-muted-foreground">
          {job.location && (
            <div className="flex items-center gap-1">
              <MapPin className="h-3 w-3" />
              <span>{job.location}</span>
            </div>
          )}
          <div className="flex items-center gap-1">
            <Users className="h-3 w-3" />
            <span>{job.total_candidates} candidates</span>
          </div>
          <div className="flex items-center gap-1">
            <Clock className="h-3 w-3" />
            <span>{formatRelativeTime(job.created_at)}</span>
          </div>
        </div>

        {job.required_skills.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-3">
            {job.required_skills.slice(0, 5).map((skill) => (
              <span
                key={skill}
                className="inline-flex items-center rounded-md bg-muted px-2 py-0.5 text-xs font-medium"
              >
                {skill}
              </span>
            ))}
            {job.required_skills.length > 5 && (
              <span className="inline-flex items-center rounded-md bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">
                +{job.required_skills.length - 5} more
              </span>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
