'use client';

import React, { useState } from 'react';
import { Users } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useCandidates, useUpdateCandidateStatus, useBulkStatusUpdate } from '@/hooks/use-candidates';
import { PageHeader } from '@/components/layout/page-header';
import { CandidateCard } from '@/components/candidates/candidate-card';
import { CandidateFiltersBar } from '@/components/candidates/candidate-filters';
import { Pagination } from '@/components/common/pagination';
import { EmptyState } from '@/components/common/empty-state';
import { Skeleton } from '@/components/ui/skeleton';
import { Button } from '@/components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { CANDIDATE_STATUS_OPTIONS, PAGINATION_CONFIG } from '@/lib/constants';
import type { Candidate, CandidateFilters, CandidateStatus } from '@/types';

export default function CandidatesPage() {
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [filters, setFilters] = useState<CandidateFilters>({});
  const [page, setPage] = useState(1);
  const [selectedCandidates, setSelectedCandidates] = useState<Candidate[]>([]);

  const { data, isLoading } = useCandidates(orgId, undefined, filters, {
    page,
    size: PAGINATION_CONFIG.defaultSize,
  });
  const bulkUpdate = useBulkStatusUpdate(orgId);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Candidates"
        description="View and manage all candidates across your organization."
      />

      <CandidateFiltersBar
        filters={filters}
        onChange={(f) => { setFilters(f); setPage(1); }}
      />

      {selectedCandidates.length > 0 && (
        <div className="flex items-center gap-3 rounded-lg border bg-card p-3">
          <span className="text-sm font-medium">{selectedCandidates.length} selected</span>
          <Select
            onValueChange={(status) => {
              bulkUpdate.mutate({
                candidateIds: selectedCandidates.map((c) => c.id),
                status: status as CandidateStatus,
              }, { onSuccess: () => setSelectedCandidates([]) });
            }}
          >
            <SelectTrigger className="w-[180px] h-8">
              <SelectValue placeholder="Change status..." />
            </SelectTrigger>
            <SelectContent>
              {CANDIDATE_STATUS_OPTIONS.map((o) => (
                <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Button variant="ghost" size="sm" onClick={() => setSelectedCandidates([])}>
            Clear
          </Button>
        </div>
      )}

      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-40" />
          ))}
        </div>
      ) : !data?.items?.length ? (
        <EmptyState
          icon={Users}
          title="No candidates found"
          description="Upload resumes to start building your candidate pool."
        />
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((candidate) => (
              <CandidateCard key={candidate.id} candidate={candidate} />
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
    </div>
  );
}
