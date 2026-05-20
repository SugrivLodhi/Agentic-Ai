import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { QUERY_KEYS, API_ROUTES } from '@/lib/constants';
import { parseApiError } from '@/lib/utils';
import type { Resume, ResumeStatus, ResumeUploadResponse } from '@/types';

interface UploadResumePayload {
  file: File;
  jobId: string;
  onProgress?: (progress: number) => void;
}

export function useUploadResume(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ file, jobId, onProgress }: UploadResumePayload) => {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('job_id', jobId);

      const { data } = await api.post<ResumeUploadResponse>(
        API_ROUTES.resumes.upload(orgId),
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          onUploadProgress: (progressEvent) => {
            if (progressEvent.total && onProgress) {
              const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
              onProgress(percent);
            }
          },
        },
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates', orgId] });
      toast.success('Resume uploaded successfully! Processing started.');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useResume(resumeId: string, orgId: string) {
  return useQuery<Resume>({
    queryKey: QUERY_KEYS.resumes.detail(orgId, resumeId),
    queryFn: async () => {
      const { data } = await api.get<Resume>(API_ROUTES.resumes.detail(orgId, resumeId));
      return data;
    },
    enabled: Boolean(resumeId) && Boolean(orgId),
  });
}

export function useResumeStatus(resumeId: string, orgId: string) {
  return useQuery<{ status: ResumeStatus; embedding_status: string; progress?: number }>({
    queryKey: QUERY_KEYS.resumes.status(orgId, resumeId),
    queryFn: async () => {
      const { data } = await api.get(API_ROUTES.resumes.status(orgId, resumeId));
      return data;
    },
    enabled: Boolean(resumeId) && Boolean(orgId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status === 'processing' || status === 'pending') {
        return 3_000;
      }
      return false;
    },
  });
}

export function useRetryProcessing(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (resumeId: string) => {
      const { data } = await api.post(API_ROUTES.resumes.retry(orgId, resumeId));
      return data;
    },
    onSuccess: (_, resumeId) => {
      queryClient.invalidateQueries({
        queryKey: QUERY_KEYS.resumes.status(orgId, resumeId),
      });
      toast.success('Reprocessing started');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useDeleteResume(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (resumeId: string) => {
      await api.delete(API_ROUTES.resumes.detail(orgId, resumeId));
      return resumeId;
    },
    onSuccess: (resumeId) => {
      queryClient.removeQueries({ queryKey: QUERY_KEYS.resumes.detail(orgId, resumeId) });
      toast.success('Resume deleted');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useResumeDownloadUrl(resumeId: string, orgId: string) {
  return useQuery<{ url: string; expires_at: string }>({
    queryKey: ['resumes', orgId, resumeId, 'download'],
    queryFn: async () => {
      const { data } = await api.get(API_ROUTES.resumes.download(orgId, resumeId));
      return data;
    },
    enabled: false,
    staleTime: 5 * 60 * 1000,
  });
}
