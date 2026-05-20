const ACCESS_TOKEN_COOKIE = 'access_token';

/** Sync JWT to cookie so Next.js middleware can gate protected routes. */
export function setAccessTokenCookie(token: string): void {
  if (typeof document === 'undefined') return;
  const maxAge = 60 * 60 * 24 * 7; // 7 days
  document.cookie = `${ACCESS_TOKEN_COOKIE}=${encodeURIComponent(token)}; path=/; max-age=${maxAge}; SameSite=Lax`;
}

export function clearAccessTokenCookie(): void {
  if (typeof document === 'undefined') return;
  document.cookie = `${ACCESS_TOKEN_COOKIE}=; path=/; max-age=0; SameSite=Lax`;
}

/** Resolve safe post-auth redirect target (defaults to dashboard). */
export function getPostAuthRedirect(callbackUrl?: string | null): string {
  if (!callbackUrl || !callbackUrl.startsWith('/') || callbackUrl.startsWith('//')) {
    return '/dashboard';
  }

  const blocked = ['/login', '/register', '/forgot-password', '/reset-password'];
  if (blocked.some((path) => callbackUrl === path || callbackUrl.startsWith(`${path}?`))) {
    return '/dashboard';
  }

  return callbackUrl;
}
