import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { QUERY_KEYS, API_ROUTES } from '@/lib/constants';
import { parseApiError } from '@/lib/utils';
import type {
  Job,
  JobStats,
  JobStatus,
  CreateJobRequest,
  PaginatedResponse,
  PaginationParams,
} from '@/types';

interface JobFilters {
  status?: JobStatus;
  job_type?: string;
  search?: string;
  location?: string;
}

export function useJobs(orgId: string, filters?: JobFilters, pagination?: PaginationParams) {
  return useQuery<PaginatedResponse<Job>>({
    queryKey: QUERY_KEYS.jobs.list(orgId, { ...filters, ...pagination }),
    queryFn: async () => {
      const { data } = await api.get<PaginatedResponse<Job>>(API_ROUTES.jobs.list(orgId), {
        params: {
          ...filters,
          page: pagination?.page ?? 1,
          size: pagination?.size ?? 20,
        },
      });
      return data;
    },
    enabled: Boolean(orgId),
    staleTime: 30_000,
  });
}

export function useJob(jobId: string, orgId: string) {
  return useQuery<Job>({
    queryKey: QUERY_KEYS.jobs.detail(orgId, jobId),
    queryFn: async () => {
      const { data } = await api.get<Job>(API_ROUTES.jobs.detail(orgId, jobId));
      return data;
    },
    enabled: Boolean(jobId) && Boolean(orgId),
  });
}

export function useJobStats(jobId: string, orgId: string) {
  return useQuery<JobStats>({
    queryKey: QUERY_KEYS.jobs.stats(orgId, jobId),
    queryFn: async () => {
      const { data } = await api.get<JobStats>(API_ROUTES.jobs.stats(orgId, jobId));
      return data;
    },
    enabled: Boolean(jobId) && Boolean(orgId),
    staleTime: 60_000,
  });
}

export function useCreateJob(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: CreateJobRequest) => {
      const { data } = await api.post<Job>(API_ROUTES.jobs.create(orgId), payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs', orgId] });
      toast.success('Job created successfully!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUpdateJob(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ jobId, payload }: { jobId: string; payload: Partial<CreateJobRequest> }) => {
      const { data } = await api.patch<Job>(API_ROUTES.jobs.detail(orgId, jobId), payload);
      return data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['jobs', orgId] });
      queryClient.setQueryData(QUERY_KEYS.jobs.detail(orgId, data.id), data);
      toast.success('Job updated successfully!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useDeleteJob(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (jobId: string) => {
      await api.delete(API_ROUTES.jobs.detail(orgId, jobId));
      return jobId;
    },
    onSuccess: (jobId) => {
      queryClient.invalidateQueries({ queryKey: ['jobs', orgId] });
      queryClient.removeQueries({ queryKey: QUERY_KEYS.jobs.detail(orgId, jobId) });
      toast.success('Job deleted successfully!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useUpdateJobStatus(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ jobId, status }: { jobId: string; status: JobStatus }) => {
      const { data } = await api.patch<Job>(API_ROUTES.jobs.detail(orgId, jobId), { status });
      return data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['jobs', orgId] });
      queryClient.setQueryData(QUERY_KEYS.jobs.detail(orgId, data.id), data);
      toast.success(`Job status updated to ${data.status}`);
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}
