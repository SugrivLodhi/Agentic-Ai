import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { QUERY_KEYS, API_ROUTES } from '@/lib/constants';
import { parseApiError } from '@/lib/utils';
import type {
  Candidate,
  CandidateStatus,
  CandidateFilters,
  PaginatedResponse,
  PaginationParams,
  RankedCandidate,
} from '@/types';

export function useCandidates(
  orgId: string,
  jobId?: string,
  filters?: CandidateFilters,
  pagination?: PaginationParams,
) {
  return useQuery<PaginatedResponse<Candidate>>({
    queryKey: QUERY_KEYS.candidates.list(orgId, { jobId, ...filters, ...pagination }),
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<Candidate>>(
        API_ROUTES.candidates.list(orgId),
        {
          params: {
            job_id: jobId,
            ...filters,
            page: pagination?.page ?? 1,
            size: pagination?.size ?? 20,
          },
        },
      );
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 30_000,
  });
}

export function useCandidate(candidateId: string, orgId: string) {
  return useQuery<Candidate>({
    queryKey: QUERY_KEYS.candidates.detail(orgId, candidateId),
    queryFn: async () => {
      const { data } = await api.get<Candidate>(
        API_ROUTES.candidates.detail(orgId, candidateId),
      );
      return data;
    },
    enabled: Boolean(candidateId) && Boolean(orgId),
  });
}

export function useCandidateAIScore(candidateId: string, orgId: string) {
  return useQuery<RankedCandidate>({
    queryKey: QUERY_KEYS.candidates.aiScore(orgId, candidateId),
    queryFn: async () => {
      const { data } = await api.get<RankedCandidate>(
        API_ROUTES.candidates.aiScore(orgId, candidateId),
      );
      return data;
    },
    enabled: Boolean(candidateId) && Boolean(orgId),
    staleTime: 5 * 60 * 1000,
  });
}

export function useCreateCandidate(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: Partial<Candidate>) => {
      const { data } = await api.post<Candidate>(API_ROUTES.candidates.create(orgId), payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates', orgId] });
      toast.success('Candidate added successfully!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUpdateCandidate(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      candidateId,
      payload,
    }: {
      candidateId: string;
      payload: Partial<Candidate>;
    }) => {
      const { data } = await api.patch<Candidate>(
        API_ROUTES.candidates.detail(orgId, candidateId),
        payload,
      );
      return data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['candidates', orgId] });
      queryClient.setQueryData(QUERY_KEYS.candidates.detail(orgId, data.id), data);
      toast.success('Candidate updated successfully!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUpdateCandidateStatus(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      candidateId,
      status,
    }: {
      candidateId: string;
      status: CandidateStatus;
    }) => {
      const { data } = await api.patch<Candidate>(
        API_ROUTES.candidates.status(orgId, candidateId),
        { status },
      );
      return data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['candidates', orgId] });
      queryClient.setQueryData(QUERY_KEYS.candidates.detail(orgId, data.id), data);
      toast.success(`Status updated to ${data.status}`);
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useBulkStatusUpdate(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      candidateIds,
      status,
    }: {
      candidateIds: string[];
      status: CandidateStatus;
    }) => {
      const { data } = await api.post(API_ROUTES.candidates.bulkStatus(orgId), {
        candidate_ids: candidateIds,
        status,
      });
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates', orgId] });
      toast.success('Bulk status update successful!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}
