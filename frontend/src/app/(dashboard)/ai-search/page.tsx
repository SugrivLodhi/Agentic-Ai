'use client';

import React, { useState } from 'react';
import { Search } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useSemanticSearch } from '@/hooks/use-ai';
import { useJobs } from '@/hooks/use-jobs';
import { PageHeader } from '@/components/layout/page-header';
import { AISearchBar } from '@/components/ai/search-bar';
import { SearchResultCard } from '@/components/ai/search-result-card';
import { EmptyState } from '@/components/common/empty-state';
import { LoadingSpinner } from '@/components/common/loading-spinner';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Label } from '@/components/ui/label';
import type { SearchResult } from '@/types';

export default function AISearchPage() {
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [results, setResults] = useState<SearchResult[]>([]);
  const [hasSearched, setHasSearched] = useState(false);
  const [jobId, setJobId] = useState<string>('all');

  const searchMutation = useSemanticSearch(orgId);
  const { data: jobsData } = useJobs(orgId);

  const handleSearch = (query: string) => {
    setHasSearched(true);
    searchMutation.mutate(
      { query, job_id: jobId !== 'all' ? jobId : undefined, top_k: 10 },
      { onSuccess: (data) => setResults(data) },
    );
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      <PageHeader
        title="AI Semantic Search"
        description="Find candidates using natural language. Describe the ideal candidate and our AI will find the best matches."
      />

      <div className="space-y-4">
        <div className="flex items-center gap-3">
          <div className="space-y-1">
            <Label>Filter by Job</Label>
            <Select value={jobId} onValueChange={setJobId}>
              <SelectTrigger className="w-[220px]">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Jobs</SelectItem>
                {jobsData?.items?.map((job) => (
                  <SelectItem key={job.id} value={job.id}>{job.title}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        <AISearchBar onSearch={handleSearch} isLoading={searchMutation.isPending} />
      </div>

      {searchMutation.isPending ? (
        <div className="flex flex-col items-center justify-center py-16 gap-3">
          <LoadingSpinner size="lg" />
          <p className="text-sm text-muted-foreground">Searching across all candidate profiles...</p>
          <div className="flex gap-1 text-xs text-muted-foreground">
            <span className="animate-pulse">Analyzing</span>
            <span className="animate-pulse [animation-delay:0.2s]">candidate</span>
            <span className="animate-pulse [animation-delay:0.4s]">embeddings</span>
          </div>
        </div>
      ) : results.length > 0 ? (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">
              {results.length} match{results.length !== 1 ? 'es' : ''} found
            </h2>
          </div>
          <div className="space-y-3">
            {results.map((result, i) => (
              <SearchResultCard key={result.candidate_id} result={result} rank={i + 1} />
            ))}
          </div>
        </div>
      ) : hasSearched ? (
        <EmptyState
          icon={Search}
          title="No matches found"
          description="Try different keywords or broaden your search criteria."
        />
      ) : null}
    </div>
  );
}
