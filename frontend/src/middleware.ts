import { NextRequest, NextResponse } from 'next/server';

/**
 * Route protection middleware.
 *
 * Strategy:
 *  - Public routes: landing page, /auth/*, /unauthorized  → always accessible
 *  - Dashboard routes: require a valid JWT access token stored in
 *    localStorage (read via cookie bridge) or an `accessToken` cookie.
 *
 * Because Next.js middleware runs in the Edge runtime it cannot access
 * localStorage directly.  Instead, the client-side auth store writes the
 * access token into a short-lived cookie named `access_token` on login and
 * clears it on logout.  Middleware reads that cookie for route gating.
 *
 * Token *validation* (signature, expiry) is NOT done here — that cost stays
 * on the API server.  Middleware only checks presence so the redirect UX is
 * instant.
 */

// Routes that are always public
const PUBLIC_PATHS = [
  '/',
  '/login',
  '/register',
  '/forgot-password',
  '/reset-password',
  '/verify-email',
  '/unauthorized',
];

const AUTH_PATHS = ['/login', '/register', '/forgot-password', '/reset-password', '/verify-email'];

// Route prefixes that require authentication
const PROTECTED_PREFIXES = ['/dashboard', '/jobs', '/candidates', '/upload', '/ai-search', '/chat', '/settings', '/billing'];

function isPublicPath(pathname: string): boolean {
  return PUBLIC_PATHS.some(
    (p) => pathname === p || pathname.startsWith(`${p}/`),
  );
}

function isProtectedPath(pathname: string): boolean {
  return PROTECTED_PREFIXES.some((prefix) => pathname.startsWith(prefix));
}

function getAccessToken(request: NextRequest): string | null {
  // Primary: dedicated cookie written by the auth store
  const cookie = request.cookies.get('access_token');
  if (cookie?.value) return cookie.value;

  // Fallback: Authorization header (useful for API routes / SSR fetches)
  const auth = request.headers.get('authorization');
  if (auth?.startsWith('Bearer ')) return auth.slice(7);

  return null;
}

export function middleware(request: NextRequest): NextResponse {
  const { pathname } = request.nextUrl;

  // Always allow Next.js internals and static assets
  if (
    pathname.startsWith('/_next') ||
    pathname.startsWith('/api/') ||
    pathname.includes('.')
  ) {
    return NextResponse.next();
  }

  const token = getAccessToken(request);
  const authenticated = Boolean(token);

  // Redirect authenticated users away from auth pages
  if (authenticated && AUTH_PATHS.some((p) => pathname === p || pathname.startsWith(`${p}/`))) {
    return NextResponse.redirect(new URL('/dashboard', request.url));
  }

  // Guard protected routes
  if (isProtectedPath(pathname) && !authenticated) {
    const loginUrl = new URL('/login', request.url);
    loginUrl.searchParams.set('callbackUrl', pathname);
    return NextResponse.redirect(loginUrl);
  }

  // Propagate request ID for tracing
  const requestId = crypto.randomUUID();
  const response = NextResponse.next();
  response.headers.set('x-request-id', requestId);

  return response;
}

export const config = {
  /*
   * Match all request paths EXCEPT:
   *  - _next/static  (static files)
   *  - _next/image   (image optimisation)
   *  - favicon.ico
   *  - public files  (images, fonts, etc.)
   */
  // eslint-disable-next-line no-useless-escape
  matcher: [String.raw`/((?!_next/static|_next/image|favicon\.ico|.*\.(?:svg|png|jpg|jpeg|gif|webp)$).*)`],
};
