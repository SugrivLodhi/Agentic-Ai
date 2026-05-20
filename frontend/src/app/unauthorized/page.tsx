'use client';

import Link from 'next/link';
import { ShieldX, ArrowLeft, Home } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useAuthStore } from '@/store/auth-store';

export default function UnauthorizedPage() {
  const { user } = useAuthStore();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full text-center space-y-6">
        {/* Icon */}
        <div className="flex justify-center">
          <div className="w-20 h-20 rounded-full bg-red-100 flex items-center justify-center">
            <ShieldX className="w-10 h-10 text-red-500" />
          </div>
        </div>

        {/* Content */}
        <div className="space-y-2">
          <h1 className="text-3xl font-bold text-slate-900">Access Denied</h1>
          <p className="text-slate-500 text-lg">
            You don&apos;t have permission to view this page.
          </p>
          {user && (
            <p className="text-sm text-slate-400">
              Signed in as{' '}
              <span className="font-medium text-slate-600">{user.email}</span>{' '}
              with role{' '}
              <span className="font-medium text-slate-600 capitalize">
                {user.role.replace('_', ' ')}
              </span>
              . Contact your organisation admin to request access.
            </p>
          )}
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Button variant="outline" onClick={() => window.history.back()} className="gap-2">
            <ArrowLeft className="w-4 h-4" />
            Go Back
          </Button>
          <Button asChild className="gap-2">
            <Link href="/dashboard">
              <Home className="w-4 h-4" />
              Dashboard
            </Link>
          </Button>
        </div>

        {/* Help text */}
        <p className="text-xs text-slate-400">
          Error 403 &bull; If you believe this is a mistake, please contact{' '}
          <a
            href="mailto:support@recruitai.dev"
            className="text-indigo-500 hover:underline"
          >
            support@recruitai.dev
          </a>
        </p>
      </div>
    </div>
  );
}
