import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { toast } from 'sonner';
import { api } from '@/lib/api';
import { QUERY_KEYS, API_ROUTES } from '@/lib/constants';
import { useAuthStore } from '@/store/auth-store';
import { useUIStore } from '@/store/ui-store';
import { parseApiError } from '@/lib/utils';
import { getPostAuthRedirect } from '@/lib/auth-cookie';
import type {
  TokenResponse,
  LoginRequest,
  RegisterRequest,
  User,
} from '@/types';

export function useCurrentUser() {
  const { isAuthenticated, setUser } = useAuthStore();

  return useQuery<User>({
    queryKey: QUERY_KEYS.auth.me,
    queryFn: async () => {
      const { data } = await api.get<User>(API_ROUTES.auth.me);
      setUser(data);
      return data;
    },
    enabled: isAuthenticated,
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
}

export function useLogin() {
  const { setUser, setTokens } = useAuthStore();
  const { setActiveOrganization } = useUIStore();
  const router = useRouter();
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (credentials: LoginRequest) => {
      const { data } = await api.post<TokenResponse>(
        API_ROUTES.auth.login,
        credentials,
      );
      return data;
    },
    onSuccess: (data) => {
      setTokens({
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      });
      setUser(data.user);
      setActiveOrganization(data.user.organization_id);
      queryClient.setQueryData(QUERY_KEYS.auth.me, data.user);
      toast.success('Welcome back!');
      const callbackUrl =
        typeof window !== 'undefined'
          ? new URLSearchParams(window.location.search).get('callbackUrl')
          : null;
      router.replace(getPostAuthRedirect(callbackUrl));
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useRegister() {
  const { setUser, setTokens } = useAuthStore();
  const { setActiveOrganization } = useUIStore();
  const router = useRouter();

  return useMutation({
    mutationFn: async (payload: RegisterRequest) => {
      const { data } = await api.post<TokenResponse>(
        API_ROUTES.auth.register,
        payload,
      );
      return data;
    },
    onSuccess: (data) => {
      setTokens({
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      });
      setUser(data.user);
      setActiveOrganization(data.user.organization_id);
      toast.success('Account created successfully!');
      router.replace('/dashboard');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useLogout() {
  const { logout } = useAuthStore();
  const router = useRouter();
  const queryClient = useQueryClient();

  return () => {
    api.post(API_ROUTES.auth.logout).catch(() => {});
    logout();
    queryClient.clear();
    router.push('/login');
    toast.success('Logged out successfully');
  };
}

export function useForgotPassword() {
  return useMutation({
    mutationFn: async (email: string) => {
      const { data } = await api.post(API_ROUTES.auth.forgotPassword, { email });
      return data;
    },
    onSuccess: () => {
      toast.success('Password reset email sent. Check your inbox.');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useResetPassword() {
  const router = useRouter();

  return useMutation({
    mutationFn: async ({ token, password }: { token: string; password: string }) => {
      const { data } = await api.post(API_ROUTES.auth.resetPassword, {
        token,
        new_password: password,
      });
      return data;
    },
    onSuccess: () => {
      toast.success('Password reset successfully. Please log in.');
      router.push('/login');
    },
    onError: (error) => {
      toast.error(parseApiError(error));
    },
  });
}

export function useRefreshToken() {
  const { setTokens } = useAuthStore();

  return useMutation({
    mutationFn: async (refreshToken: string) => {
      const { data } = await api.post<TokenResponse>(API_ROUTES.auth.refresh, {
        refresh_token: refreshToken,
      });
      return data;
    },
    onSuccess: (data) => {
      setTokens({
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      });
    },
  });
}
