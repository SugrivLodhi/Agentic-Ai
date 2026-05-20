import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import type { User } from '@/types';
import { clearAccessTokenCookie, setAccessTokenCookie } from '@/lib/auth-cookie';

interface Tokens {
  accessToken: string;
  refreshToken: string;
}

interface AuthStore {
  user: User | null;
  tokens: Tokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  setUser: (user: User) => void;
  setTokens: (tokens: Tokens) => void;
  setLoading: (loading: boolean) => void;
  logout: () => void;
  initializeFromStorage: () => void;
}

export const useAuthStore = create<AuthStore>()(
  persist(
    (set, get) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,
      isLoading: true,

      setUser: (user: User) => {
        set({ user, isAuthenticated: true, isLoading: false });
      },

      setTokens: (tokens: Tokens) => {
        setAccessTokenCookie(tokens.accessToken);
        set({ tokens });
      },

      setLoading: (loading: boolean) => {
        set({ isLoading: loading });
      },

      logout: () => {
        clearAccessTokenCookie();
        set({
          user: null,
          tokens: null,
          isAuthenticated: false,
          isLoading: false,
        });
      },

      initializeFromStorage: () => {
        const state = get();
        if (state.tokens?.accessToken) {
          setAccessTokenCookie(state.tokens.accessToken);
        }
        if (state.tokens && state.user) {
          set({ isAuthenticated: true, isLoading: false });
        } else {
          set({ isLoading: false });
        }
      },
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        user: state.user,
        tokens: state.tokens,
        isAuthenticated: state.isAuthenticated,
      }),
    },
  ),
);
