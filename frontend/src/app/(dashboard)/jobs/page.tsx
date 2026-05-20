'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { Plus, Search } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useJobs, useUpdateJobStatus, useDeleteJob } from '@/hooks/use-jobs';
import { PageHeader } from '@/components/layout/page-header';
import { JobCard } from '@/components/jobs/job-card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { EmptyState } from '@/components/common/empty-state';
import { Pagination } from '@/components/common/pagination';
import { ConfirmDialog } from '@/components/common/confirm-dialog';
import { JOB_STATUS_OPTIONS, JOB_TYPE_OPTIONS, PAGINATION_CONFIG } from '@/lib/constants';
import type { JobStatus } from '@/types';

export default function JobsPage() {
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [search, setSearch] = useState('');
  const [status, setStatus] = useState<JobStatus | 'all'>('all');
  const [page, setPage] = useState(1);
  const [deleteJobId, setDeleteJobId] = useState<string | null>(null);

  const { data, isLoading } = useJobs(
    orgId,
    {
      search: search || undefined,
      status: status !== 'all' ? status : undefined,
    },
    { page, size: PAGINATION_CONFIG.defaultSize },
  );

  const updateStatus = useUpdateJobStatus(orgId);
  const deleteJob = useDeleteJob(orgId);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Jobs"
        description="Manage your open positions and track candidate pipelines."
        action={
          <Button asChild>
            <Link href="/jobs/new">
              <Plus className="mr-2 h-4 w-4" /> Create Job
            </Link>
          </Button>
        }
      />

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search jobs..."
            className="pl-9"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          />
        </div>
        <Select value={status} onValueChange={(v) => { setStatus(v as JobStatus | 'all'); setPage(1); }}>
          <SelectTrigger className="w-[160px]">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Statuses</SelectItem>
            {JOB_STATUS_OPTIONS.map((o) => (
              <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Jobs Grid */}
      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-48" />
          ))}
        </div>
      ) : !data?.items?.length ? (
        <EmptyState
          icon={Plus}
          title="No jobs yet"
          description="Create your first job posting to start attracting candidates."
          action={{ label: 'Create Job', onClick: () => {} }}
        />
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                onDelete={(id) => setDeleteJobId(id)}
                onStatusChange={(id, s) => updateStatus.mutate({ jobId: id, status: s })}
              />
            ))}
          </div>
          {data.pages > 1 && (
            <Pagination
              page={data.page}
              totalPages={data.pages}
              pageSize={data.size}
              total={data.total}
              onPageChange={setPage}
            />
          )}
        </>
      )}

      <ConfirmDialog
        open={!!deleteJobId}
        onOpenChange={(open) => !open && setDeleteJobId(null)}
        title="Delete Job"
        description="This will permanently delete the job and all associated data. This action cannot be undone."
        confirmLabel="Delete Job"
        isLoading={deleteJob.isPending}
        onConfirm={() => {
          if (deleteJobId) {
            deleteJob.mutate(deleteJobId, { onSuccess: () => setDeleteJobId(null) });
          }
        }}
      />
    </div>
  );
}
