'use client';

import React, { useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ArrowLeft, MapPin, Users, Briefcase, Bot, Settings2 } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useJob, useJobStats, useUpdateJobStatus, useDeleteJob } from '@/hooks/use-jobs';
import { useCandidates, useUpdateCandidateStatus } from '@/hooks/use-candidates';
import { useSemanticSearch } from '@/hooks/use-ai';
import { PageHeader } from '@/components/layout/page-header';
import { JobStatusBadge } from '@/components/jobs/job-status-badge';
import { CandidateCard } from '@/components/candidates/candidate-card';
import { AISearchBar } from '@/components/ai/search-bar';
import { SearchResultCard } from '@/components/ai/search-result-card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { ConfirmDialog } from '@/components/common/confirm-dialog';
import { FullPageLoader } from '@/components/common/loading-spinner';
import { EmptyState } from '@/components/common/empty-state';
import { formatJobType, formatCurrency } from '@/lib/utils';
import type { SearchResult } from '@/types';

export default function JobDetailPage() {
  const { jobId } = useParams<{ jobId: string }>();
  const router = useRouter();
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [deleteOpen, setDeleteOpen] = useState(false);
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);

  const { data: job, isLoading: jobLoading } = useJob(jobId, orgId);
  const { data: stats } = useJobStats(jobId, orgId);
  const { data: candidatesData, isLoading: candidatesLoading } = useCandidates(orgId, jobId);
  const updateStatus = useUpdateJobStatus(orgId);
  const deleteJob = useDeleteJob(orgId);
  const searchMutation = useSemanticSearch(orgId);
  const updateCandidateStatus = useUpdateCandidateStatus(orgId);

  if (jobLoading) return <FullPageLoader />;
  if (!job) return <EmptyState title="Job not found" description="This job may have been deleted." />;

  return (
    <div className="space-y-6">
      <div className="flex items-start gap-4">
        <Button variant="ghost" size="icon" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4" />
        </Button>
        <div className="flex-1">
          <PageHeader
            title={job.title}
            description={job.department ?? ''}
            className="mb-0"
            action={
              <div className="flex gap-2">
                {job.status === 'active' ? (
                  <Button variant="outline" size="sm" onClick={() => updateStatus.mutate({ jobId, status: 'paused' })}>
                    Pause Job
                  </Button>
                ) : job.status !== 'closed' ? (
                  <Button variant="outline" size="sm" onClick={() => updateStatus.mutate({ jobId, status: 'active' })}>
                    Activate
                  </Button>
                ) : null}
                <Button variant="destructive" size="sm" onClick={() => setDeleteOpen(true)}>
                  Delete
                </Button>
              </div>
            }
          />
          <div className="flex flex-wrap items-center gap-3 mt-2">
            <JobStatusBadge status={job.status} />
            <span className="text-sm text-muted-foreground">{formatJobType(job.job_type)}</span>
            {job.location && (
              <span className="flex items-center gap-1 text-sm text-muted-foreground">
                <MapPin className="h-3 w-3" /> {job.location}
              </span>
            )}
            {job.salary_min && job.salary_max && (
              <span className="text-sm text-muted-foreground">
                {formatCurrency(job.salary_min)} – {formatCurrency(job.salary_max)}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-3 grid-cols-2 sm:grid-cols-4">
        {[
          { label: 'Total', value: stats?.total_candidates ?? 0 },
          { label: 'Screened', value: stats?.screened_candidates ?? 0 },
          { label: 'Shortlisted', value: stats?.shortlisted_candidates ?? 0 },
          { label: 'Avg Score', value: stats?.avg_ai_score ? `${Math.round(stats.avg_ai_score)}` : 'N/A' },
        ].map((s) => (
          <Card key={s.label}>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold">{s.value}</p>
              <p className="text-xs text-muted-foreground">{s.label}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Tabs defaultValue="candidates">
        <TabsList>
          <TabsTrigger value="candidates"><Users className="mr-2 h-4 w-4" />Candidates</TabsTrigger>
          <TabsTrigger value="ai-search"><Bot className="mr-2 h-4 w-4" />AI Search</TabsTrigger>
          <TabsTrigger value="overview"><Briefcase className="mr-2 h-4 w-4" />Overview</TabsTrigger>
        </TabsList>

        <TabsContent value="candidates" className="mt-4 space-y-4">
          {candidatesLoading ? (
            Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-28" />)
          ) : !candidatesData?.items?.length ? (
            <EmptyState
              icon={Users}
              title="No candidates yet"
              description="Upload resumes to start screening candidates for this job."
            />
          ) : (
            candidatesData.items.map((c) => <CandidateCard key={c.id} candidate={c} />)
          )}
        </TabsContent>

        <TabsContent value="ai-search" className="mt-4 space-y-6">
          <AISearchBar
            isLoading={searchMutation.isPending}
            onSearch={(query) => {
              searchMutation.mutate({ query, job_id: jobId }, {
                onSuccess: (data) => setSearchResults(data),
              });
            }}
          />
          {searchResults.length > 0 && (
            <div className="space-y-3">
              {searchResults.map((r, i) => (
                <SearchResultCard key={r.candidate_id} result={r} rank={i + 1} />
              ))}
            </div>
          )}
        </TabsContent>

        <TabsContent value="overview" className="mt-4">
          <Card>
            <CardHeader><CardTitle className="text-base">Job Description</CardTitle></CardHeader>
            <CardContent>
              <p className="text-sm whitespace-pre-wrap leading-relaxed text-muted-foreground">{job.description}</p>
              {job.requirements && (
                <>
                  <h4 className="font-medium mt-6 mb-2">Requirements</h4>
                  <p className="text-sm whitespace-pre-wrap leading-relaxed text-muted-foreground">{job.requirements}</p>
                </>
              )}
              {job.required_skills.length > 0 && (
                <div className="mt-6">
                  <h4 className="font-medium mb-2">Required Skills</h4>
                  <div className="flex flex-wrap gap-2">
                    {job.required_skills.map((s) => (
                      <span key={s} className="rounded-md bg-secondary px-3 py-1 text-sm">{s}</span>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      <ConfirmDialog
        open={deleteOpen}
        onOpenChange={setDeleteOpen}
        title="Delete Job"
        description="This will permanently delete the job and all its candidates. This cannot be undone."
        confirmLabel="Delete Job"
        isLoading={deleteJob.isPending}
        onConfirm={() => {
          deleteJob.mutate(jobId, { onSuccess: () => router.push('/jobs') });
        }}
      />
    </div>
  );
}
