import React from 'react';
import {
  UserPlus,
  Briefcase,
  FileText,
  Search,
  RefreshCw,
  ArrowRight,
} from 'lucide-react';
import { formatRelativeTime } from '@/lib/utils';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { ActivityEvent, ActivityEventType } from '@/types';

const eventConfig: Record<ActivityEventType, { icon: React.ElementType; color: string }> = {
  candidate_added: { icon: UserPlus, color: 'text-blue-500 bg-blue-50 dark:bg-blue-950' },
  candidate_status_changed: { icon: ArrowRight, color: 'text-purple-500 bg-purple-50 dark:bg-purple-950' },
  job_created: { icon: Briefcase, color: 'text-green-500 bg-green-50 dark:bg-green-950' },
  job_status_changed: { icon: RefreshCw, color: 'text-orange-500 bg-orange-50 dark:bg-orange-950' },
  resume_processed: { icon: FileText, color: 'text-indigo-500 bg-indigo-50 dark:bg-indigo-950' },
  ai_search: { icon: Search, color: 'text-pink-500 bg-pink-50 dark:bg-pink-950' },
  member_invited: { icon: UserPlus, color: 'text-teal-500 bg-teal-50 dark:bg-teal-950' },
};

interface ActivityFeedProps {
  events: ActivityEvent[];
  isLoading?: boolean;
}

export function ActivityFeed({ events, isLoading }: ActivityFeedProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Recent Activity</CardTitle>
      </CardHeader>
      <CardContent className="px-6 pb-6">
        {isLoading ? (
          <div className="space-y-4">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="flex items-start gap-3">
                <div className="h-8 w-8 rounded-full bg-muted animate-pulse" />
                <div className="flex-1 space-y-2">
                  <div className="h-3 bg-muted rounded animate-pulse w-3/4" />
                  <div className="h-3 bg-muted rounded animate-pulse w-1/2" />
                </div>
              </div>
            ))}
          </div>
        ) : events.length === 0 ? (
          <p className="text-center text-sm text-muted-foreground py-8">
            No recent activity
          </p>
        ) : (
          <div className="space-y-4">
            {events.map((event) => {
              const config = eventConfig[event.type] ?? eventConfig.candidate_added;
              const Icon = config.icon;
              return (
                <div key={event.id} className="flex items-start gap-3">
                  <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${config.color}`}>
                    <Icon className="h-4 w-4" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium">{event.title}</p>
                    <p className="text-xs text-muted-foreground">{event.description}</p>
                  </div>
                  <time className="text-xs text-muted-foreground shrink-0">
                    {formatRelativeTime(event.timestamp)}
                  </time>
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
