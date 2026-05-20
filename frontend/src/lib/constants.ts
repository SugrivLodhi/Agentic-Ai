import type { CandidateStatus, JobStatus, JobType, PlanType, UserRole } from '@/types';

// ─── Job Options ─────────────────────────────────────────────────────────────
export const JOB_STATUS_OPTIONS: { value: JobStatus; label: string }[] = [
  { value: 'draft', label: 'Draft' },
  { value: 'active', label: 'Active' },
  { value: 'paused', label: 'Paused' },
  { value: 'closed', label: 'Closed' },
  { value: 'archived', label: 'Archived' },
];

export const JOB_TYPE_OPTIONS: { value: JobType; label: string }[] = [
  { value: 'full_time', label: 'Full Time' },
  { value: 'part_time', label: 'Part Time' },
  { value: 'contract', label: 'Contract' },
  { value: 'internship', label: 'Internship' },
  { value: 'remote', label: 'Remote' },
];

// ─── Candidate Status ─────────────────────────────────────────────────────────
export const CANDIDATE_STATUS_OPTIONS: {
  value: CandidateStatus;
  label: string;
  color: string;
}[] = [
  { value: 'new', label: 'New', color: '#3b82f6' },
  { value: 'screening', label: 'Screening', color: '#eab308' },
  { value: 'shortlisted', label: 'Shortlisted', color: '#a855f7' },
  { value: 'interview', label: 'Interview', color: '#6366f1' },
  { value: 'offered', label: 'Offered', color: '#f97316' },
  { value: 'hired', label: 'Hired', color: '#22c55e' },
  { value: 'rejected', label: 'Rejected', color: '#ef4444' },
];

// ─── Plan Features ────────────────────────────────────────────────────────────
export const PLAN_FEATURES: Record<PlanType, { name: string; features: string[]; price: number; maxJobs: number; maxMembers: number; aiSearches: number }> = {
  free: {
    name: 'Free',
    price: 0,
    maxJobs: 2,
    maxMembers: 1,
    aiSearches: 10,
    features: [
      '2 active jobs',
      '1 team member',
      '10 AI searches/month',
      'Basic resume parsing',
      'Email support',
    ],
  },
  starter: {
    name: 'Starter',
    price: 49,
    maxJobs: 10,
    maxMembers: 5,
    aiSearches: 100,
    features: [
      '10 active jobs',
      '5 team members',
      '100 AI searches/month',
      'Advanced AI scoring',
      'Interview question generation',
      'Priority support',
    ],
  },
  professional: {
    name: 'Professional',
    price: 99,
    maxJobs: 50,
    maxMembers: 20,
    aiSearches: 500,
    features: [
      '50 active jobs',
      '20 team members',
      '500 AI searches/month',
      'RAG-powered chat assistant',
      'Custom scoring weights',
      'API access',
      'Dedicated support',
    ],
  },
  enterprise: {
    name: 'Enterprise',
    price: 0,
    maxJobs: -1,
    maxMembers: -1,
    aiSearches: -1,
    features: [
      'Unlimited jobs',
      'Unlimited team members',
      'Unlimited AI searches',
      'Custom integrations',
      'On-premise deployment',
      'SLA guarantee',
      '24/7 support',
    ],
  },
};

// ─── Role Permissions ─────────────────────────────────────────────────────────
export const ROLE_PERMISSIONS: Record<UserRole, string[]> = {
  super_admin: ['*'],
  org_admin: [
    'jobs:create', 'jobs:edit', 'jobs:delete', 'jobs:view',
    'candidates:create', 'candidates:edit', 'candidates:delete', 'candidates:view',
    'resumes:upload', 'resumes:delete', 'resumes:view',
    'ai:search', 'ai:chat',
    'members:invite', 'members:remove', 'members:edit',
    'org:edit',
  ],
  recruiter: [
    'jobs:create', 'jobs:edit', 'jobs:view',
    'candidates:create', 'candidates:edit', 'candidates:view',
    'resumes:upload', 'resumes:view',
    'ai:search', 'ai:chat',
  ],
  viewer: [
    'jobs:view',
    'candidates:view',
    'resumes:view',
    'ai:search',
  ],
};

// ─── File Upload ──────────────────────────────────────────────────────────────
export const FILE_UPLOAD_CONFIG = {
  maxSize: 10 * 1024 * 1024, // 10MB
  acceptedTypes: {
    'application/pdf': ['.pdf'],
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    'application/msword': ['.doc'],
  },
  maxFiles: 20,
};

// ─── API Routes ───────────────────────────────────────────────────────────────
export const API_ROUTES = {
  auth: {
    login: '/auth/login',
    register: '/auth/register',
    logout: '/auth/logout',
    me: '/auth/me',
    refresh: '/auth/refresh',
    forgotPassword: '/auth/forgot-password',
    resetPassword: '/auth/reset-password',
  },
  organizations: {
    base: (orgId: string) => `/organizations/${orgId}`,
    stats: (orgId: string) => `/organizations/${orgId}/stats`,
    members: (orgId: string) => `/organizations/${orgId}/members`,
    invite: (orgId: string) => `/organizations/${orgId}/members/invite`,
    member: (orgId: string, memberId: string) => `/organizations/${orgId}/members/${memberId}`,
  },
  jobs: {
    list: (orgId: string) => `/organizations/${orgId}/jobs`,
    create: (orgId: string) => `/organizations/${orgId}/jobs`,
    detail: (orgId: string, jobId: string) => `/organizations/${orgId}/jobs/${jobId}`,
    stats: (orgId: string, jobId: string) => `/organizations/${orgId}/jobs/${jobId}/stats`,
  },
  candidates: {
    list: (orgId: string) => `/organizations/${orgId}/candidates`,
    create: (orgId: string) => `/organizations/${orgId}/candidates`,
    detail: (orgId: string, candidateId: string) => `/organizations/${orgId}/candidates/${candidateId}`,
    status: (orgId: string, candidateId: string) => `/organizations/${orgId}/candidates/${candidateId}/status`,
    bulkStatus: (orgId: string) => `/organizations/${orgId}/candidates/bulk-status`,
    aiScore: (orgId: string, candidateId: string) => `/organizations/${orgId}/candidates/${candidateId}/ai-score`,
  },
  resumes: {
    upload: (orgId: string) => `/organizations/${orgId}/resumes/upload`,
    detail: (orgId: string, resumeId: string) => `/organizations/${orgId}/resumes/${resumeId}`,
    status: (orgId: string, resumeId: string) => `/organizations/${orgId}/resumes/${resumeId}/status`,
    retry: (orgId: string, resumeId: string) => `/organizations/${orgId}/resumes/${resumeId}/retry`,
    download: (orgId: string, resumeId: string) => `/organizations/${orgId}/resumes/${resumeId}/download`,
  },
  ai: {
    search: (orgId: string) => `/organizations/${orgId}/ai/search`,
    chat: (orgId: string) => `/organizations/${orgId}/ai/chat`,
    rank: (orgId: string, jobId: string) => `/organizations/${orgId}/jobs/${jobId}/rank-candidates`,
    interviewQuestions: (orgId: string, candidateId: string) => `/organizations/${orgId}/candidates/${candidateId}/interview-questions`,
  },
} as const;

// ─── Query Keys ───────────────────────────────────────────────────────────────
export const QUERY_KEYS = {
  auth: {
    me: ['auth', 'me'] as const,
  },
  organizations: {
    detail: (orgId: string) => ['organizations', orgId] as const,
    stats: (orgId: string) => ['organizations', orgId, 'stats'] as const,
    members: (orgId: string) => ['organizations', orgId, 'members'] as const,
  },
  jobs: {
    list: (orgId: string, filters?: object) => ['jobs', orgId, filters] as const,
    detail: (orgId: string, jobId: string) => ['jobs', orgId, jobId] as const,
    stats: (orgId: string, jobId: string) => ['jobs', orgId, jobId, 'stats'] as const,
  },
  candidates: {
    list: (orgId: string, filters?: object) => ['candidates', orgId, filters] as const,
    detail: (orgId: string, candidateId: string) => ['candidates', orgId, candidateId] as const,
    aiScore: (orgId: string, candidateId: string) => ['candidates', orgId, candidateId, 'ai-score'] as const,
  },
  resumes: {
    detail: (orgId: string, resumeId: string) => ['resumes', orgId, resumeId] as const,
    status: (orgId: string, resumeId: string) => ['resumes', orgId, resumeId, 'status'] as const,
  },
} as const;

// ─── Pagination ───────────────────────────────────────────────────────────────
export const PAGINATION_CONFIG = {
  defaultPage: 1,
  defaultSize: 20,
  pageSizeOptions: [10, 20, 50, 100],
};

// ─── Navigation Items ─────────────────────────────────────────────────────────
export const NAV_ITEMS = [
  { href: '/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' },
  { href: '/jobs', label: 'Jobs', icon: 'Briefcase' },
  { href: '/candidates', label: 'Candidates', icon: 'Users' },
  { href: '/upload', label: 'Upload', icon: 'Upload' },
  { href: '/ai-search', label: 'AI Search', icon: 'Search' },
  { href: '/chat', label: 'AI Assistant', icon: 'MessageSquare' },
  { href: '/settings', label: 'Settings', icon: 'Settings' },
] as const;
