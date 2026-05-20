import { useMutation, useQuery } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { API_ROUTES } from '@/lib/constants';
import { buildSSEUrl, parseApiError } from '@/lib/utils';
import type {
  SearchResult,
  SemanticSearchRequest,
  RankedCandidate,
  InterviewQuestion,
  ChatMessage,
} from '@/types';

export function useSemanticSearch(orgId: string) {
  return useMutation({
    mutationFn: async (payload: SemanticSearchRequest) => {
      const { data } = await api.post<SearchResult[]>(
        API_ROUTES.ai.search(orgId),
        payload,
      );
      return data;
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useRankCandidates(orgId: string) {
  return useMutation({
    mutationFn: async ({ jobId }: { jobId: string }) => {
      const { data } = await api.post<RankedCandidate[]>(
        API_ROUTES.ai.rank(orgId, jobId),
      );
      return data;
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useGenerateInterviewQuestions(orgId: string) {
  return useMutation({
    mutationFn: async (candidateId: string) => {
      const { data } = await api.post<InterviewQuestion[]>(
        API_ROUTES.ai.interviewQuestions(orgId, candidateId),
      );
      return data;
    },
    onSuccess: () => {
      toast.success('Interview questions generated!');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useChatWithAI(orgId: string) {
  const streamChat = async (
    message: string,
    jobId: string | undefined,
    conversationHistory: { role: string; content: string }[],
    onChunk: (chunk: string) => void,
    onDone: () => void,
    onError: (err: string) => void,
  ) => {
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}${API_ROUTES.ai.chat(orgId)}`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${getStoredToken()}`,
          },
          body: JSON.stringify({
            message,
            job_id: jobId,
            conversation_history: conversationHistory,
            stream: true,
          }),
        },
      );

      if (!response.ok) {
        onError('Failed to connect to AI service');
        return;
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        onError('No response stream');
        return;
      }

      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          onDone();
          break;
        }

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6).trim();
            if (data === '[DONE]') {
              onDone();
              return;
            }
            try {
              const parsed = JSON.parse(data) as { content?: string };
              if (parsed.content) {
                onChunk(parsed.content);
              }
            } catch {
              onChunk(data);
            }
          }
        }
      }
    } catch (err) {
      onError(err instanceof Error ? err.message : 'Stream error');
    }
  };

  return { streamChat };
}

function getStoredToken(): string | null {
  if (typeof window === 'undefined') return null;
  try {
    const stored = localStorage.getItem('auth-storage');
    if (!stored) return null;
    const parsed = JSON.parse(stored) as {
      state?: { tokens?: { accessToken?: string } };
    };
    return parsed?.state?.tokens?.accessToken ?? null;
  } catch {
    return null;
  }
}
