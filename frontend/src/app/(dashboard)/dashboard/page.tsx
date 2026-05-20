'use client';

import React from 'react';
import Link from 'next/link';
import { Briefcase, Users, BarChart3, Search, Plus, Upload } from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { useAuthStore } from '@/store/auth-store';
import { useUIStore } from '@/store/ui-store';
import { useOrganizationStats } from '@/hooks/use-organization';
import { PageHeader } from '@/components/layout/page-header';
import { StatsCard } from '@/components/dashboard/stats-card';
import { ActivityFeed } from '@/components/dashboard/activity-feed';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';

const MOCK_CHART_DATA = [
  { job: 'Backend Eng', candidates: 42 },
  { job: 'Frontend Dev', candidates: 31 },
  { job: 'DevOps', candidates: 18 },
  { job: 'Data Sci', candidates: 27 },
  { job: 'Product Mgr', candidates: 15 },
];

const MOCK_ACTIVITY = [
  {
    id: '1',
    type: 'candidate_added' as const,
    title: 'New candidate added',
    description: 'Alice Johnson applied for Senior Backend Engineer',
    timestamp: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
  },
  {
    id: '2',
    type: 'resume_processed' as const,
    title: 'Resume processed',
    description: 'AI analysis complete for 3 new candidates',
    timestamp: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
  },
  {
    id: '3',
    type: 'ai_search' as const,
    title: 'AI Search performed',
    description: 'Search: "Python developer with ML experience"',
    timestamp: new Date(Date.now() - 45 * 60 * 1000).toISOString(),
  },
  {
    id: '4',
    type: 'job_created' as const,
    title: 'New job posted',
    description: 'Frontend Developer position created',
    timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
  },
];

export default function DashboardPage() {
  const { user } = useAuthStore();
  const { activeOrganizationId } = useUIStore();
  const { data: stats, isLoading } = useOrganizationStats(activeOrganizationId ?? '');

  const greeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  };

  return (
    <div className="space-y-8">
      <PageHeader
        title={`${greeting()}, ${user?.full_name?.split(' ')[0] ?? 'there'} 👋`}
        description="Here's what's happening with your recruitment pipeline today."
        action={
          <div className="flex gap-2">
            <Button variant="outline" asChild>
              <Link href="/upload">
                <Upload className="mr-2 h-4 w-4" /> Upload Resumes
              </Link>
            </Button>
            <Button asChild>
              <Link href="/jobs/new">
                <Plus className="mr-2 h-4 w-4" /> Create Job
              </Link>
            </Button>
          </div>
        }
      />

      {/* Stats Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {isLoading ? (
          Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-32 w-full" />
          ))
        ) : (
          <>
            <StatsCard
              label="Total Jobs"
              value={stats?.total_jobs ?? 0}
              icon={Briefcase}
              change={12}
              changeLabel="vs last month"
            />
            <StatsCard
              label="Total Candidates"
              value={stats?.total_candidates ?? 0}
              icon={Users}
              change={8}
              changeLabel="vs last month"
            />
            <StatsCard
              label="Screened Today"
              value={stats?.screened_candidates ?? 0}
              icon={BarChart3}
              change={-3}
              changeLabel="vs yesterday"
            />
            <StatsCard
              label="AI Searches"
              value={`${stats?.ai_searches_used ?? 0}/${stats?.ai_searches_limit ?? '∞'}`}
              icon={Search}
            />
          </>
        )}
      </div>

      {/* Charts + Activity */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">Candidates per Job</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={MOCK_CHART_DATA} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="job" tick={{ fontSize: 12 }} className="fill-muted-foreground" />
                <YAxis tick={{ fontSize: 12 }} className="fill-muted-foreground" />
                <Tooltip
                  contentStyle={{
                    background: 'hsl(var(--card))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="candidates" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <ActivityFeed events={MOCK_ACTIVITY} />
      </div>

      {/* Quick Actions */}
      <div>
        <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {[
            {
              title: 'Create a Job',
              description: 'Post a new position and start collecting candidates',
              icon: Briefcase,
              href: '/jobs/new',
              color: 'bg-blue-500/10 text-blue-600',
            },
            {
              title: 'Upload Resumes',
              description: 'Batch upload and AI-parse candidate resumes',
              icon: Upload,
              href: '/upload',
              color: 'bg-green-500/10 text-green-600',
            },
            {
              title: 'AI Semantic Search',
              description: 'Find candidates using natural language',
              icon: Search,
              href: '/ai-search',
              color: 'bg-purple-500/10 text-purple-600',
            },
          ].map((action) => {
            const Icon = action.icon;
            return (
              <Link key={action.title} href={action.href}>
                <Card className="cursor-pointer hover:shadow-md transition-shadow h-full">
                  <CardContent className="p-5">
                    <div className={`flex h-10 w-10 items-center justify-center rounded-lg mb-3 ${action.color}`}>
                      <Icon className="h-5 w-5" />
                    </div>
                    <h3 className="font-semibold text-sm mb-1">{action.title}</h3>
                    <p className="text-xs text-muted-foreground">{action.description}</p>
                  </CardContent>
                </Card>
              </Link>
            );
          })}
        </div>
      </div>
    </div>
  );
}
