// ─── Auth ──────────────────────────────────────────────────────────────────
export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  organization_id: string;
  avatar_url?: string;
  is_verified: boolean;
  created_at: string;
}

export type UserRole = 'super_admin' | 'org_admin' | 'recruiter' | 'viewer';

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface AuthState {
  user: User | null;
  tokens: { accessToken: string; refreshToken: string } | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  password: string;
  org_name: string;
}

// ─── Organization ───────────────────────────────────────────────────────────
export interface Organization {
  id: string;
  name: string;
  slug: string;
  plan_type: PlanType;
  max_members: number;
  max_jobs: number;
  logo_url?: string;
  website?: string;
  industry?: string;
  is_active: boolean;
  created_at: string;
}

export type PlanType = 'free' | 'starter' | 'professional' | 'enterprise';

export interface OrganizationMember {
  id: string;
  user_id: string;
  organization_id: string;
  role: UserRole;
  user: User;
  joined_at: string;
}

export interface OrganizationStats {
  total_jobs: number;
  active_jobs: number;
  total_candidates: number;
  screened_candidates: number;
  total_members: number;
  ai_searches_used: number;
  ai_searches_limit: number;
}

// ─── Subscription & Billing ──────────────────────────────────────────────────
export type SubscriptionPlan = 'free' | 'starter' | 'professional' | 'enterprise';
export type SubscriptionStatus = 'active' | 'trialing' | 'past_due' | 'cancelled' | 'unpaid';

export interface SubscriptionResponse {
  id: string;
  organization_id: string;
  plan: SubscriptionPlan;
  status: SubscriptionStatus;
  stripe_subscription_id?: string;
  stripe_customer_id?: string;
  current_period_start?: string;
  current_period_end?: string;
  cancel_at_period_end: boolean;
  trial_end?: string;
}

export interface UsageFeatureStat {
  feature: string;
  count: number;
  total_tokens: number;
  total_cost_usd: number;
}

export interface UsageResponse {
  organization_id: string;
  usage: UsageFeatureStat[];
}

export interface InviteMemberRequest {
  email: string;
  role: UserRole;
}

export interface UpdateMemberRoleRequest {
  role: UserRole;
}

// ─── Jobs ───────────────────────────────────────────────────────────────────
export interface Job {
  id: string;
  title: string;
  description: string;
  requirements?: string;
  status: JobStatus;
  job_type: JobType;
  location?: string;
  department?: string;
  salary_min?: number;
  salary_max?: number;
  required_skills: string[];
  required_experience_years?: number;
  total_candidates: number;
  qdrant_collection_id?: string;
  organization_id: string;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export type JobStatus = 'draft' | 'active' | 'paused' | 'closed' | 'archived';
export type JobType = 'full_time' | 'part_time' | 'contract' | 'internship' | 'remote';

export interface JobStats {
  total_candidates: number;
  screened_candidates: number;
  shortlisted_candidates: number;
  hired_candidates: number;
  rejected_candidates: number;
  avg_ai_score: number;
}

export interface CreateJobRequest {
  title: string;
  description: string;
  requirements?: string;
  job_type: JobType;
  location?: string;
  department?: string;
  salary_min?: number;
  salary_max?: number;
  required_skills: string[];
  required_experience_years?: number;
}

// ─── Candidates ─────────────────────────────────────────────────────────────
export interface Candidate {
  id: string;
  first_name: string;
  last_name: string;
  email: string;
  phone?: string;
  status: CandidateStatus;
  source: CandidateSource;
  ai_score?: number;
  ai_score_explanation?: string;
  skills: string[];
  experience_years?: number;
  education_level?: string;
  current_title?: string;
  current_company?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  job_id: string;
  organization_id: string;
  created_at: string;
  updated_at: string;
}

export type CandidateStatus =
  | 'new'
  | 'screening'
  | 'shortlisted'
  | 'interview'
  | 'offered'
  | 'hired'
  | 'rejected';

export type CandidateSource = 'upload' | 'manual' | 'api' | 'referral';

export interface CandidateFilters {
  status?: CandidateStatus[];
  score_min?: number;
  score_max?: number;
  skills?: string[];
  experience_min?: number;
  experience_max?: number;
  search?: string;
}

// ─── Resumes ────────────────────────────────────────────────────────────────
export interface Resume {
  id: string;
  candidate_id: string;
  file_name: string;
  file_size: number;
  file_type: string;
  file_url?: string;
  status: ResumeStatus;
  embedding_status: EmbeddingStatus;
  chunk_count?: number;
  processed_at?: string;
  error_message?: string;
  created_at: string;
}

export type ResumeStatus = 'pending' | 'processing' | 'completed' | 'failed';
export type EmbeddingStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface ResumeUploadResponse {
  resume_id: string;
  candidate_id: string;
  status: ResumeStatus;
  message: string;
}

// ─── AI ─────────────────────────────────────────────────────────────────────
export interface SearchResult {
  candidate_id: string;
  candidate_name: string;
  score: number;
  explanation: string;
  skills: string[];
  experience_years?: number;
  current_title?: string;
  email: string;
}

export interface SemanticSearchRequest {
  query: string;
  job_id?: string;
  top_k?: number;
  score_threshold?: number;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: ChatSource[];
  timestamp: string;
}

export interface ChatSource {
  candidate_id: string;
  candidate_name: string;
  relevance: number;
}

export interface ChatRequest {
  message: string;
  job_id?: string;
  conversation_history?: { role: string; content: string }[];
}

export interface RankedCandidate {
  candidate_id: string;
  candidate_name: string;
  overall_score: number;
  skill_score: number;
  experience_score: number;
  education_score: number;
  semantic_score: number;
  explanation: string;
  rank: number;
}

export interface InterviewQuestion {
  id: string;
  question: string;
  category: InterviewQuestionCategory;
  difficulty: 'easy' | 'medium' | 'hard';
  expected_answer?: string;
}

export type InterviewQuestionCategory =
  | 'technical'
  | 'behavioral'
  | 'situational'
  | 'cultural_fit'
  | 'experience';

// ─── Pagination ──────────────────────────────────────────────────────────────
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface PaginationParams {
  page: number;
  size: number;
}

// ─── API ─────────────────────────────────────────────────────────────────────
export interface ApiError {
  message: string;
  detail?: string | Record<string, string[]>;
  status_code: number;
}

export interface SuccessResponse<T = void> {
  data: T;
  message?: string;
}

// ─── Dashboard ───────────────────────────────────────────────────────────────
export interface ActivityEvent {
  id: string;
  type: ActivityEventType;
  title: string;
  description: string;
  timestamp: string;
  meta?: Record<string, string>;
}

export type ActivityEventType =
  | 'candidate_added'
  | 'candidate_status_changed'
  | 'job_created'
  | 'job_status_changed'
  | 'resume_processed'
  | 'ai_search'
  | 'member_invited';

export interface DashboardStats {
  total_jobs: number;
  active_jobs: number;
  total_candidates: number;
  screened_today: number;
  ai_searches_today: number;
  recent_activity: ActivityEvent[];
}

// ─── Notification ────────────────────────────────────────────────────────────
export interface Notification {
  id: string;
  title: string;
  message: string;
  type: 'info' | 'success' | 'warning' | 'error';
  read: boolean;
  timestamp: string;
}

// ─── Form Types ───────────────────────────────────────────────────────────────
export interface InviteMemberRequest {
  email: string;
  role: UserRole;
}

export interface UpdateMemberRoleRequest {
  role: UserRole;
}
