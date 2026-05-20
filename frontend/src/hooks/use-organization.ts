import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { QUERY_KEYS, API_ROUTES } from '@/lib/constants';
import { parseApiError } from '@/lib/utils';
import type {
  Organization,
  OrganizationStats,
  OrganizationMember,
  InviteMemberRequest,
  UpdateMemberRoleRequest,
  UserRole,
  SubscriptionResponse,
  UsageResponse,
} from '@/types';

export function useOrganization(orgId: string) {
  return useQuery<Organization>({
    queryKey: QUERY_KEYS.organizations.detail(orgId),
    queryFn: async () => {
      const { data } = await api.get<Organization>(API_ROUTES.organizations.base(orgId));
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 5 * 60 * 1000,
  });
}

export function useOrganizationStats(orgId: string) {
  return useQuery<OrganizationStats>({
    queryKey: QUERY_KEYS.organizations.stats(orgId),
    queryFn: async () => {
      const { data } = await api.get<OrganizationStats>(API_ROUTES.organizations.stats(orgId));
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 60_000,
    refetchInterval: 5 * 60 * 1000,
  });
}

export function useUpdateOrganization(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: Partial<Organization> & { logo?: File }) => {
      if (payload.logo) {
        const formData = new FormData();
        formData.append('logo', payload.logo);
        (Object.keys(payload) as Array<keyof typeof payload>).forEach((key) => {
          if (key === 'logo') return;
          const value = payload[key];
          if (value === undefined || value === null) return;
          formData.append(key, value instanceof File ? value : String(value));
        });
        const { data } = await api.patch<Organization>(
          API_ROUTES.organizations.base(orgId),
          formData,
          { headers: { 'Content-Type': 'multipart/form-data' } },
        );
        return data;
      }

      const { data } = await api.patch<Organization>(
        API_ROUTES.organizations.base(orgId),
        payload,
      );
      return data;
    },
    onSuccess: (data: Organization) => {
      queryClient.setQueryData(QUERY_KEYS.organizations.detail(orgId), data);
      toast.success('Organization updated successfully!');
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useOrganizationMembers(orgId: string) {
  return useQuery<OrganizationMember[]>({
    queryKey: QUERY_KEYS.organizations.members(orgId),
    queryFn: async () => {
      const { data } = await api.get<OrganizationMember[]>(
        API_ROUTES.organizations.members(orgId),
      );
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 2 * 60 * 1000,
  });
}

export function useInviteMember(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: InviteMemberRequest) => {
      const { data } = await api.post(API_ROUTES.organizations.invite(orgId), payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.organizations.members(orgId) });
      toast.success('Invitation sent successfully!');
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useRemoveMember(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (memberId: string) => {
      await api.delete(API_ROUTES.organizations.member(orgId, memberId));
      return memberId;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.organizations.members(orgId) });
      toast.success('Member removed successfully');
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUpdateMemberRole(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ memberId, role }: { memberId: string; role: UserRole }) => {
      const { data } = await api.patch<OrganizationMember>(
        API_ROUTES.organizations.member(orgId, memberId),
        { role } satisfies UpdateMemberRoleRequest,
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.organizations.members(orgId) });
      toast.success('Role updated successfully');
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

// ── Subscription & Billing ────────────────────────────────────────────────────

export function useSubscription(orgId: string) {
  return useQuery<SubscriptionResponse>({
    queryKey: [...QUERY_KEYS.organizations.detail(orgId), 'subscription'],
    queryFn: async () => {
      const { data } = await api.get<SubscriptionResponse>(
        `${API_ROUTES.organizations.base(orgId)}/subscription`,
      );
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 5 * 60 * 1000,
  });
}

export function useUpgradeSubscription(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: { plan: string }) => {
      const { data } = await api.post(
        `${API_ROUTES.organizations.base(orgId)}/subscription/upgrade`,
        payload,
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: [...QUERY_KEYS.organizations.detail(orgId), 'subscription'],
      });
      queryClient.invalidateQueries({
        queryKey: QUERY_KEYS.organizations.detail(orgId),
      });
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useCancelSubscription(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      const { data } = await api.post(
        `${API_ROUTES.organizations.base(orgId)}/subscription/cancel`,
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: [...QUERY_KEYS.organizations.detail(orgId), 'subscription'],
      });
    },
    onError: (error: unknown) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUsage(orgId: string) {
  return useQuery<UsageResponse>({
    queryKey: [...QUERY_KEYS.organizations.detail(orgId), 'usage'],
    queryFn: async () => {
      const { data } = await api.get<UsageResponse>(
        `${API_ROUTES.organizations.base(orgId)}/usage`,
      );
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 5 * 60 * 1000,
  });
}
