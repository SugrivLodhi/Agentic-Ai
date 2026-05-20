'use client';

import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Loader2, Building2 } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useOrganization, useUpdateOrganization, useOrganizationStats } from '@/hooks/use-organization';
import { PageHeader } from '@/components/layout/page-header';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { PLAN_FEATURES } from '@/lib/constants';
import { formatCurrency } from '@/lib/utils';
import Link from 'next/link';

const orgSchema = z.object({
  name: z.string().min(2, 'Organization name must be at least 2 characters'),
  website: z.string().url('Invalid URL').optional().or(z.literal('')),
  industry: z.string().optional(),
});

type OrgForm = z.infer<typeof orgSchema>;

export default function SettingsPage() {
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? '';

  const { data: org, isLoading } = useOrganization(orgId);
  const { data: stats } = useOrganizationStats(orgId);
  const updateOrg = useUpdateOrganization(orgId);

  const { register, handleSubmit, formState: { errors } } = useForm<OrgForm>({
    resolver: zodResolver(orgSchema),
    values: {
      name: org?.name ?? '',
      website: org?.website ?? '',
      industry: org?.industry ?? '',
    },
  });

  const plan = org ? PLAN_FEATURES[org.plan_type] : null;

  if (isLoading) return <Skeleton className="h-96" />;

  return (
    <div className="space-y-6 max-w-3xl">
      <PageHeader
        title="Settings"
        description="Manage your organization preferences and subscription."
      />

      <Tabs defaultValue="general">
        <TabsList>
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="team">Team</TabsTrigger>
          <TabsTrigger value="subscription">Subscription</TabsTrigger>
        </TabsList>

        <TabsContent value="general" className="mt-4">
          <Card>
            <CardHeader>
              <CardTitle>Organization Details</CardTitle>
              <CardDescription>Update your organization information.</CardDescription>
            </CardHeader>
            <CardContent>
              <form
                onSubmit={handleSubmit((data) => updateOrg.mutate(data))}
                className="space-y-4"
              >
                <div className="space-y-2">
                  <Label htmlFor="name">Organization Name</Label>
                  <Input id="name" {...register('name')} />
                  {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="industry">Industry</Label>
                  <Input id="industry" placeholder="e.g. Technology, Finance, Healthcare" {...register('industry')} />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="website">Website</Label>
                  <Input id="website" placeholder="https://yourcompany.com" {...register('website')} />
                  {errors.website && <p className="text-sm text-destructive">{errors.website.message}</p>}
                </div>
                <Button type="submit" disabled={updateOrg.isPending}>
                  {updateOrg.isPending && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                  Save Changes
                </Button>
              </form>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="team" className="mt-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Team Members</CardTitle>
                <CardDescription>Manage your team and their permissions.</CardDescription>
              </div>
              <Button asChild>
                <Link href="/settings/team">Manage Team</Link>
              </Button>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Click Manage Team to invite members and assign roles.
              </p>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="subscription" className="mt-4 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Current Plan: {plan?.name}</CardTitle>
              <CardDescription>
                {plan?.price === 0 && org?.plan_type !== 'enterprise'
                  ? 'Free tier'
                  : org?.plan_type === 'enterprise'
                    ? 'Custom enterprise pricing'
                    : `${formatCurrency(plan?.price ?? 0)}/month`}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {stats && (
                <div className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Active Jobs</span>
                      <span>{stats.active_jobs} / {plan?.maxJobs === -1 ? '∞' : plan?.maxJobs}</span>
                    </div>
                    {plan?.maxJobs !== -1 && (
                      <Progress value={(stats.active_jobs / (plan?.maxJobs ?? 1)) * 100} className="h-2" />
                    )}
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>AI Searches This Month</span>
                      <span>{stats.ai_searches_used} / {plan?.aiSearches === -1 ? '∞' : plan?.aiSearches}</span>
                    </div>
                    {plan?.aiSearches !== -1 && (
                      <Progress
                        value={(stats.ai_searches_used / (plan?.aiSearches ?? 1)) * 100}
                        className="h-2"
                      />
                    )}
                  </div>
                </div>
              )}

              {org?.plan_type !== 'enterprise' && (
                <div className="flex flex-wrap gap-2">
                  <Button asChild>
                    <Link href="/#pricing">Upgrade Plan</Link>
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
