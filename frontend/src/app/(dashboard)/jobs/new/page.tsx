'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { ArrowLeft } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useCreateJob } from '@/hooks/use-jobs';
import { PageHeader } from '@/components/layout/page-header';
import { JobForm } from '@/components/jobs/job-form';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';

export default function NewJobPage() {
  const router = useRouter();
  const { activeOrganizationId } = useUIStore();
  const createJob = useCreateJob(activeOrganizationId ?? '');

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4" />
        </Button>
        <PageHeader
          title="Create New Job"
          description="Fill in the details below to post a new position."
          className="mb-0"
        />
      </div>

      <Card>
        <CardContent className="pt-6">
          <JobForm
            onSubmit={(data) => {
              createJob.mutate(data, {
                onSuccess: (job) => router.push(`/jobs/${job.id}`),
              });
            }}
            isSubmitting={createJob.isPending}
          />
        </CardContent>
      </Card>
    </div>
  );
}
