'use client';

import React, { useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import {
  ArrowLeft,
  Mail,
  Phone,
  MapPin,
  Linkedin,
  Github,
  Globe,
  Briefcase,
  GraduationCap,
  Bot,
} from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useCandidate, useUpdateCandidateStatus } from '@/hooks/use-candidates';
import { useGenerateInterviewQuestions } from '@/hooks/use-ai';
import { PageHeader } from '@/components/layout/page-header';
import { AIScoreBadge } from '@/components/candidates/ai-score-badge';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { FullPageLoader } from '@/components/common/loading-spinner';
import { EmptyState } from '@/components/common/empty-state';
import { getInitials, getStatusColor, capitalize } from '@/lib/utils';
import { CANDIDATE_STATUS_OPTIONS } from '@/lib/constants';
import type { CandidateStatus, InterviewQuestion } from '@/types';

export default function CandidateDetailPage() {
  const { candidateId } = useParams<{ candidateId: string }>();
  const router = useRouter();
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);

  const { data: candidate, isLoading } = useCandidate(candidateId, orgId);
  const updateStatus = useUpdateCandidateStatus(orgId);
  const generateQuestions = useGenerateInterviewQuestions(orgId);

  if (isLoading) return <FullPageLoader />;
  if (!candidate) return <EmptyState title="Candidate not found" description="This candidate may have been removed." />;

  const fullName = `${candidate.first_name} ${candidate.last_name}`;

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      <div className="flex items-start gap-4">
        <Button variant="ghost" size="icon" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4" />
        </Button>
        <div className="flex-1">
          <PageHeader title={fullName} className="mb-0" />
        </div>
      </div>

      {/* Profile Header */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-start gap-6">
            <Avatar className="h-20 w-20 shrink-0">
              <AvatarFallback className="text-2xl font-bold bg-primary/10 text-primary">
                {getInitials(fullName)}
              </AvatarFallback>
            </Avatar>
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-4 flex-wrap">
                <div>
                  <h2 className="text-xl font-bold">{fullName}</h2>
                  {candidate.current_title && (
                    <p className="text-muted-foreground">{candidate.current_title}</p>
                  )}
                  {candidate.current_company && (
                    <p className="text-sm text-muted-foreground">{candidate.current_company}</p>
                  )}
                </div>
                <div className="flex items-center gap-3">
                  {candidate.ai_score !== undefined && candidate.ai_score !== null && (
                    <AIScoreBadge score={candidate.ai_score} size="lg" />
                  )}
                  <Select
                    value={candidate.status}
                    onValueChange={(v) =>
                      updateStatus.mutate({ candidateId, status: v as CandidateStatus })
                    }
                  >
                    <SelectTrigger className="w-[150px]">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {CANDIDATE_STATUS_OPTIONS.map((o) => (
                        <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="flex flex-wrap gap-x-4 gap-y-2 mt-4 text-sm text-muted-foreground">
                {candidate.email && (
                  <a href={`mailto:${candidate.email}`} className="flex items-center gap-1 hover:text-foreground">
                    <Mail className="h-4 w-4" /> {candidate.email}
                  </a>
                )}
                {candidate.phone && (
                  <span className="flex items-center gap-1">
                    <Phone className="h-4 w-4" /> {candidate.phone}
                  </span>
                )}
                {candidate.location && (
                  <span className="flex items-center gap-1">
                    <MapPin className="h-4 w-4" /> {candidate.location}
                  </span>
                )}
                {candidate.linkedin_url && (
                  <a href={candidate.linkedin_url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 hover:text-foreground">
                    <Linkedin className="h-4 w-4" /> LinkedIn
                  </a>
                )}
                {candidate.github_url && (
                  <a href={candidate.github_url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 hover:text-foreground">
                    <Github className="h-4 w-4" /> GitHub
                  </a>
                )}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Tabs defaultValue="profile">
        <TabsList>
          <TabsTrigger value="profile">Profile</TabsTrigger>
          <TabsTrigger value="ai-analysis">AI Analysis</TabsTrigger>
          <TabsTrigger value="interview">Interview Questions</TabsTrigger>
        </TabsList>

        <TabsContent value="profile" className="mt-4 space-y-4">
          {candidate.skills.length > 0 && (
            <Card>
              <CardHeader><CardTitle className="text-sm">Skills</CardTitle></CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-2">
                  {candidate.skills.map((skill) => (
                    <Badge key={skill} variant="secondary">{skill}</Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
          <div className="grid gap-4 sm:grid-cols-2">
            {candidate.experience_years !== undefined && (
              <Card>
                <CardContent className="flex items-center gap-3 pt-6">
                  <Briefcase className="h-5 w-5 text-muted-foreground shrink-0" />
                  <div>
                    <p className="text-sm font-medium">Experience</p>
                    <p className="text-2xl font-bold">{candidate.experience_years} years</p>
                  </div>
                </CardContent>
              </Card>
            )}
            {candidate.education_level && (
              <Card>
                <CardContent className="flex items-center gap-3 pt-6">
                  <GraduationCap className="h-5 w-5 text-muted-foreground shrink-0" />
                  <div>
                    <p className="text-sm font-medium">Education</p>
                    <p className="text-base font-semibold">{candidate.education_level}</p>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </TabsContent>

        <TabsContent value="ai-analysis" className="mt-4">
          <Card>
            <CardHeader><CardTitle className="text-sm">AI Score Explanation</CardTitle></CardHeader>
            <CardContent>
              {candidate.ai_score_explanation ? (
                <p className="text-sm text-muted-foreground leading-relaxed whitespace-pre-wrap">
                  {candidate.ai_score_explanation}
                </p>
              ) : (
                <EmptyState
                  icon={Bot}
                  title="No AI analysis yet"
                  description="AI analysis will appear after resume processing is complete."
                />
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="interview" className="mt-4 space-y-4">
          <div className="flex justify-end">
            <Button
              onClick={() => {
                generateQuestions.mutate(candidateId, {
                  onSuccess: (data) => setQuestions(data),
                });
              }}
              disabled={generateQuestions.isPending}
            >
              <Bot className="mr-2 h-4 w-4" />
              {generateQuestions.isPending ? 'Generating...' : 'Generate Questions'}
            </Button>
          </div>
          {questions.length > 0 ? (
            <div className="space-y-3">
              {questions.map((q, i) => (
                <Card key={q.id}>
                  <CardContent className="pt-4 pb-4">
                    <div className="flex items-start gap-3">
                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-bold text-primary">
                        {i + 1}
                      </span>
                      <div className="flex-1">
                        <p className="text-sm font-medium">{q.question}</p>
                        <div className="flex gap-2 mt-2">
                          <Badge variant="outline" className="text-xs">{capitalize(q.category)}</Badge>
                          <Badge variant="outline" className="text-xs">{capitalize(q.difficulty)}</Badge>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <EmptyState
              icon={Bot}
              title="No interview questions yet"
              description="Click Generate Questions to create AI-tailored questions for this candidate."
            />
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}
