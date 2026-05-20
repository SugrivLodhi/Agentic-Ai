import axios, {
  AxiosError,
  AxiosInstance,
  InternalAxiosRequestConfig,
} from 'axios';
import type { ApiError } from '@/types';
import { clearAccessTokenCookie, setAccessTokenCookie } from '@/lib/auth-cookie';

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1';
const AI_API_URL = process.env.NEXT_PUBLIC_AI_SERVICE_URL ?? 'http://localhost:8001/api/v1';

function getAccessToken(): string | null {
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

function getRefreshToken(): string | null {
  if (typeof window === 'undefined') return null;
  try {
    const stored = localStorage.getItem('auth-storage');
    if (!stored) return null;
    const parsed = JSON.parse(stored) as {
      state?: { tokens?: { refreshToken?: string } };
    };
    return parsed?.state?.tokens?.refreshToken ?? null;
  } catch {
    return null;
  }
}

function clearAuthStorage(): void {
  if (typeof window !== 'undefined') {
    clearAccessTokenCookie();
    localStorage.removeItem('auth-storage');
  }
}

let isRefreshing = false;
let refreshSubscribers: ((token: string) => void)[] = [];

function subscribeTokenRefresh(cb: (token: string) => void) {
  refreshSubscribers.push(cb);
}

function onRefreshed(token: string) {
  refreshSubscribers.forEach((cb) => cb(token));
  refreshSubscribers = [];
}

function addAuthInterceptor(instance: AxiosInstance): void {
  instance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      const token = getAccessToken();
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error),
  );

  instance.interceptors.response.use(
    (response) => response,
    async (error: AxiosError) => {
      const originalRequest = error.config as InternalAxiosRequestConfig & {
        _retry?: boolean;
      };

      if (error.response?.status === 401 && !originalRequest._retry) {
        if (isRefreshing) {
          return new Promise((resolve) => {
            subscribeTokenRefresh((token) => {
              if (originalRequest.headers) {
                originalRequest.headers.Authorization = `Bearer ${token}`;
              }
              resolve(instance(originalRequest));
            });
          });
        }

        originalRequest._retry = true;
        isRefreshing = true;

        const refreshToken = getRefreshToken();
        if (!refreshToken) {
          clearAuthStorage();
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
          return Promise.reject(error);
        }

        try {
          const response = await axios.post<{ access_token: string }>(
            `${API_URL}/auth/refresh`,
            { refresh_token: refreshToken },
          );
          const newToken = response.data.access_token;

          // Update stored token
          const stored = localStorage.getItem('auth-storage');
          if (stored) {
            const parsed = JSON.parse(stored) as {
              state?: { tokens?: { accessToken?: string } };
            };
            if (parsed?.state?.tokens) {
              parsed.state.tokens.accessToken = newToken;
              localStorage.setItem('auth-storage', JSON.stringify(parsed));
            }
          }
          setAccessTokenCookie(newToken);

          onRefreshed(newToken);
          isRefreshing = false;

          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${newToken}`;
          }
          return instance(originalRequest);
        } catch {
          isRefreshing = false;
          clearAuthStorage();
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
          return Promise.reject(error);
        }
      }

      if (error.response?.status === 403) {
        if (typeof window !== 'undefined') {
          window.location.href = '/unauthorized';
        }
      }

      // Transform error to ApiError type
      const apiError: ApiError = {
        message:
          (error.response?.data as { message?: string })?.message ??
          error.message ??
          'An unexpected error occurred',
        detail: (error.response?.data as { detail?: string })?.detail,
        status_code: error.response?.status ?? 500,
      };

      return Promise.reject(apiError);
    },
  );
}

export const api: AxiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30_000,
});

export const aiApi: AxiosInstance = axios.create({
  baseURL: AI_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60_000,
});

addAuthInterceptor(api);
addAuthInterceptor(aiApi);

export function buildSSEUrl(path: string): string {
  const token = getAccessToken();
  const url = new URL(`${API_URL}${path}`);
  if (token) url.searchParams.set('token', token);
  return url.toString();
}
