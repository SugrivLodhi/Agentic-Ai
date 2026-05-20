'use client';

import React from 'react';
import { useUIStore } from '@/store/ui-store';
import { useJobs } from '@/hooks/use-jobs';
import { useUploadResume } from '@/hooks/use-resumes';
import { PageHeader } from '@/components/layout/page-header';
import { UploadDropzone } from '@/components/resume/upload-dropzone';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { FileText, Zap, Database } from 'lucide-react';

export default function UploadPage() {
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [selectedJobId, setSelectedJobId] = React.useState<string>('');
  const { data: jobsData } = useJobs(orgId, { status: 'active' });
  const uploadResume = useUploadResume(orgId);

  const handleUpload = async (file: File, jobId: string, onProgress: (p: number) => void) => {
    await uploadResume.mutateAsync({ file, jobId, onProgress });
  };

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <PageHeader
        title="Upload Resumes"
        description="Upload candidate resumes for AI-powered parsing and scoring."
      />

      {/* How it works */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { icon: FileText, title: 'Upload', desc: 'PDF or DOCX files up to 10MB each' },
          { icon: Zap, title: 'AI Parse', desc: 'Extract skills, experience, education automatically' },
          { icon: Database, title: 'Embed', desc: 'Index in vector database for semantic search' },
        ].map((step) => {
          const Icon = step.icon;
          return (
            <div key={step.title} className="flex flex-col items-center text-center p-4 rounded-lg border bg-card">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 mb-3">
                <Icon className="h-5 w-5 text-primary" />
              </div>
              <p className="text-sm font-medium">{step.title}</p>
              <p className="text-xs text-muted-foreground mt-1">{step.desc}</p>
            </div>
          );
        })}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Upload Configuration</CardTitle>
          <CardDescription>Select a job to associate the candidates with.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="job">Select Job *</Label>
            <Select value={selectedJobId} onValueChange={setSelectedJobId}>
              <SelectTrigger id="job">
                <SelectValue placeholder="Choose a job position..." />
              </SelectTrigger>
              <SelectContent>
                {jobsData?.items?.map((job) => (
                  <SelectItem key={job.id} value={job.id}>
                    {job.title}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {selectedJobId ? (
            <UploadDropzone jobId={selectedJobId} onUpload={handleUpload} />
          ) : (
            <div className="flex items-center justify-center rounded-xl border-2 border-dashed border-muted py-12 text-muted-foreground">
              <p className="text-sm">Select a job above to enable upload</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
