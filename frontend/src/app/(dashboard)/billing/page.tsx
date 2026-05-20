'use client';

import { useState } from 'react';
import { Check, Zap, Building2, Rocket, Crown, AlertTriangle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { PageHeader } from '@/components/layout/page-header';
import { LoadingSpinner } from '@/components/common/loading-spinner';
import { ConfirmDialog } from '@/components/common/confirm-dialog';
import { useOrganization, useOrganizationStats } from '@/hooks/use-organization';
import { useSubscription, useUpgradeSubscription, useCancelSubscription, useUsage } from '@/hooks/use-organization';
import { useAuthStore } from '@/store/auth-store';
import { useUIStore } from '@/store/ui-store';
import { cn } from '@/lib/utils';
import { toast } from 'sonner';

const PLANS = [
  {
    id: 'free',
    name: 'Free',
    price: 0,
    icon: Zap,
    color: 'text-slate-600',
    bgColor: 'bg-slate-50',
    borderColor: 'border-slate-200',
    description: 'For individuals getting started',
    features: [
      '5 team members',
      '3 active jobs',
      '100 candidates',
      'Basic AI resume parsing',
      'Email support',
    ],
    limits: { members: 5, jobs: 3, candidates: 100 },
  },
  {
    id: 'starter',
    name: 'Starter',
    price: 49,
    icon: Rocket,
    color: 'text-indigo-600',
    bgColor: 'bg-indigo-50',
    borderColor: 'border-indigo-200',
    description: 'For growing recruitment teams',
    features: [
      '10 team members',
      '10 active jobs',
      '500 candidates',
      'AI resume parsing & scoring',
      'Semantic candidate search',
      'Interview question generation',
      'Priority email support',
    ],
    limits: { members: 10, jobs: 10, candidates: 500 },
    popular: true,
  },
  {
    id: 'professional',
    name: 'Professional',
    price: 99,
    icon: Building2,
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
    borderColor: 'border-purple-200',
    description: 'For professional recruitment agencies',
    features: [
      '25 team members',
      '50 active jobs',
      '2,000 candidates',
      'All AI features + RAG chat',
      'Advanced analytics',
      'Bulk operations',
      'API access',
      'Slack integration',
      'Dedicated account manager',
    ],
    limits: { members: 25, jobs: 50, candidates: 2000 },
  },
  {
    id: 'enterprise',
    name: 'Enterprise',
    price: null,
    icon: Crown,
    color: 'text-amber-600',
    bgColor: 'bg-amber-50',
    borderColor: 'border-amber-200',
    description: 'For large organisations',
    features: [
      'Unlimited team members',
      'Unlimited jobs',
      'Unlimited candidates',
      'Custom AI model fine-tuning',
      'SSO / SAML',
      'Advanced RBAC',
      'SLA guarantees',
      'On-premise deployment option',
      '24/7 phone support',
    ],
    limits: { members: 100, jobs: 500, candidates: 99999 },
  },
] as const;

type PlanId = (typeof PLANS)[number]['id'];

export default function BillingPage() {
  const { user } = useAuthStore();
  const { activeOrganizationId } = useUIStore();
  const orgId = activeOrganizationId ?? user?.organization_id ?? '';

  const { data: org, isLoading: orgLoading } = useOrganization(orgId);
  const { data: stats } = useOrganizationStats(orgId);
  const { data: subscription, isLoading: subLoading } = useSubscription(orgId);
  const { data: usage } = useUsage(orgId);
  const upgradeMutation = useUpgradeSubscription(orgId);
  const cancelMutation = useCancelSubscription(orgId);

  const [selectedPlan, setSelectedPlan] = useState<PlanId | null>(null);
  const [showUpgradeConfirm, setShowUpgradeConfirm] = useState(false);
  const [showCancelConfirm, setShowCancelConfirm] = useState(false);

  const currentPlan = subscription?.plan ?? 'free';
  const activePlanConfig = PLANS.find((p) => p.id === currentPlan);

  if (orgLoading || subLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  const handleUpgrade = async () => {
    if (!selectedPlan) return;
    try {
      await upgradeMutation.mutateAsync({ plan: selectedPlan });
      toast.success(`Upgraded to ${selectedPlan} plan!`);
      setShowUpgradeConfirm(false);
      setSelectedPlan(null);
    } catch {
      toast.error('Failed to upgrade plan. Please try again.');
    }
  };

  const handleCancel = async () => {
    try {
      await cancelMutation.mutateAsync();
      toast.success('Subscription will be cancelled at the end of the billing period.');
      setShowCancelConfirm(false);
    } catch {
      toast.error('Failed to cancel subscription.');
    }
  };

  const getUsagePercent = (used: number, max: number) =>
    Math.min(Math.round((used / max) * 100), 100);

  return (
    <div className="space-y-8">
      <PageHeader
        title="Billing & Subscription"
        description="Manage your plan, usage, and payment details"
      />

      {/* Current Plan Summary */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="text-lg">Current Plan</CardTitle>
              <CardDescription>
                {subscription?.cancel_at_period_end
                  ? 'Your subscription is set to cancel at the end of the billing period.'
                  : `You are on the ${currentPlan} plan.`}
              </CardDescription>
            </div>
            <Badge
              variant="outline"
              className={cn(
                'text-sm font-semibold capitalize px-3 py-1',
                activePlanConfig?.color,
              )}
            >
              {currentPlan}
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {subscription?.cancel_at_period_end && (
            <div className="flex items-center gap-3 p-3 bg-amber-50 border border-amber-200 rounded-lg text-amber-700 text-sm">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>
                Your subscription will be cancelled at the end of the current billing period.
                Upgrade to keep access.
              </span>
            </div>
          )}

          {/* Usage meters */}
          {org && stats && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {[
                {
                  label: 'Team Members',
                  used: stats.total_members ?? 0,
                  max: org.max_members,
                },
                {
                  label: 'Active Jobs',
                  used: stats.active_jobs ?? 0,
                  max: org.max_jobs,
                },
                {
                  label: 'Candidates',
                  used: stats.total_candidates ?? 0,
                  max: org.max_candidates,
                },
              ].map(({ label, used, max }) => {
                const pct = getUsagePercent(used, max);
                return (
                  <div key={label} className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-slate-600">{label}</span>
                      <span className="font-medium text-slate-900">
                        {used.toLocaleString()} / {max.toLocaleString()}
                      </span>
                    </div>
                    <Progress
                      value={pct}
                      className={cn(
                        'h-2',
                        pct >= 90 && '[&>div]:bg-red-500',
                        pct >= 70 && pct < 90 && '[&>div]:bg-amber-500',
                      )}
                    />
                    <p className="text-xs text-slate-400">{pct}% used</p>
                  </div>
                );
              })}
            </div>
          )}

          {/* AI usage */}
          {usage && usage.usage.length > 0 && (
            <>
              <Separator />
              <div>
                <h4 className="text-sm font-medium text-slate-700 mb-3">
                  AI Feature Usage (All Time)
                </h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {usage.usage.map((u) => (
                    <div
                      key={u.feature}
                      className="text-center p-3 bg-slate-50 rounded-lg"
                    >
                      <p className="text-2xl font-bold text-slate-900">
                        {u.count.toLocaleString()}
                      </p>
                      <p className="text-xs text-slate-500 capitalize mt-1">
                        {u.feature.replace('_', ' ')}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {currentPlan !== 'free' && !subscription?.cancel_at_period_end && (
            <div className="flex justify-end">
              <Button
                variant="outline"
                size="sm"
                className="text-red-600 border-red-200 hover:bg-red-50"
                onClick={() => setShowCancelConfirm(true)}
              >
                Cancel Subscription
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Plans */}
      <div>
        <h2 className="text-xl font-semibold text-slate-900 mb-2">Available Plans</h2>
        <p className="text-slate-500 text-sm mb-6">
          Upgrade or downgrade at any time. Changes take effect immediately.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
          {PLANS.map((plan) => {
            const Icon = plan.icon;
            const isCurrent = plan.id === currentPlan;
            const isEnterprise = plan.id === 'enterprise';

            return (
              <Card
                key={plan.id}
                className={cn(
                  'relative transition-all duration-200 hover:shadow-md cursor-pointer',
                  plan.popular && 'ring-2 ring-indigo-500',
                  isCurrent && 'ring-2 ring-green-500',
                )}
                onClick={() => {
                  if (!isCurrent && !isEnterprise) {
                    setSelectedPlan(plan.id as PlanId);
                    setShowUpgradeConfirm(true);
                  }
                }}
              >
                {plan.popular && !isCurrent && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <Badge className="bg-indigo-600 text-white text-xs">Most Popular</Badge>
                  </div>
                )}
                {isCurrent && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <Badge className="bg-green-600 text-white text-xs">Current Plan</Badge>
                  </div>
                )}

                <CardHeader className="pb-4">
                  <div
                    className={cn(
                      'w-10 h-10 rounded-lg flex items-center justify-center mb-3',
                      plan.bgColor,
                    )}
                  >
                    <Icon className={cn('w-5 h-5', plan.color)} />
                  </div>
                  <CardTitle className="text-base">{plan.name}</CardTitle>
                  <div className="mt-2">
                    {plan.price === null ? (
                      <span className="text-2xl font-bold text-slate-900">Custom</span>
                    ) : plan.price === 0 ? (
                      <span className="text-2xl font-bold text-slate-900">Free</span>
                    ) : (
                      <span className="text-2xl font-bold text-slate-900">
                        ${plan.price}
                        <span className="text-sm font-normal text-slate-400">/mo</span>
                      </span>
                    )}
                  </div>
                  <CardDescription className="text-xs">{plan.description}</CardDescription>
                </CardHeader>

                <CardContent className="space-y-4">
                  <ul className="space-y-2">
                    {plan.features.map((feature) => (
                      <li key={feature} className="flex items-start gap-2 text-sm">
                        <Check className="w-4 h-4 text-green-500 shrink-0 mt-0.5" />
                        <span className="text-slate-600">{feature}</span>
                      </li>
                    ))}
                  </ul>

                  {isEnterprise ? (
                    <Button
                      className="w-full"
                      variant="outline"
                      onClick={(e) => {
                        e.stopPropagation();
                        window.open('mailto:sales@recruitai.dev', '_blank');
                      }}
                    >
                      Contact Sales
                    </Button>
                  ) : isCurrent ? (
                    <Button className="w-full" variant="outline" disabled>
                      Current Plan
                    </Button>
                  ) : (
                    <Button
                      className="w-full"
                      variant={plan.popular ? 'default' : 'outline'}
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedPlan(plan.id as PlanId);
                        setShowUpgradeConfirm(true);
                      }}
                    >
                      {plan.price !== null && plan.price > (activePlanConfig?.price ?? 0)
                        ? 'Upgrade'
                        : 'Switch'}
                    </Button>
                  )}
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>

      {/* Upgrade confirm dialog */}
      <ConfirmDialog
        open={showUpgradeConfirm}
        onOpenChange={setShowUpgradeConfirm}
        title={`Switch to ${selectedPlan} plan?`}
        description={`You will be switched to the ${selectedPlan} plan immediately. In production this would charge your payment method on file.`}
        confirmLabel="Confirm Switch"
        onConfirm={handleUpgrade}
        isLoading={upgradeMutation.isPending}
      />

      {/* Cancel confirm dialog */}
      <ConfirmDialog
        open={showCancelConfirm}
        onOpenChange={setShowCancelConfirm}
        title="Cancel your subscription?"
        description="Your subscription will remain active until the end of the current billing period. After that, your account will revert to the Free plan."
        confirmLabel="Yes, Cancel"
        variant="destructive"
        onConfirm={handleCancel}
        isLoading={cancelMutation.isPending}
      />
    </div>
  );
}
