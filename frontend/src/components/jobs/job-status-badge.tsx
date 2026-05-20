import React from 'react';
import { Badge } from '@/components/ui/badge';
import { getStatusColor } from '@/lib/utils';
import type { JobStatus } from '@/types';

interface JobStatusBadgeProps {
  status: JobStatus;
  className?: string;
}

const statusLabels: Record<JobStatus, string> = {
  draft: 'Draft',
  active: 'Active',
  paused: 'Paused',
  closed: 'Closed',
  archived: 'Archived',
};

export function JobStatusBadge({ status, className }: JobStatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${getStatusColor(status)} ${className ?? ''}`}
    >
      {statusLabels[status]}
    </span>
  );
}
