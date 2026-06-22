export interface User {
  id: number;
  email: string;
  full_name: string;
  github_username: string | null;
  is_active: boolean;
  is_verified: boolean;
  is_admin: boolean;
  oauth_provider: string | null;
  created_at: string;
}

export interface Submission {
  id: number;
  github_url: string;
  repo_name: string;
  submitter_name: string;
  submitter_email: string;
  status: "pending" | "processing" | "completed" | "failed";
  submitted_at: string;
}

export interface Highlight {
  title: string;
  description: string;
}

export interface Feedback {
  id: number;
  submission_id: number;
  roast_text: string;
  highlights: Highlight[];
  score: number;
  leaderboard_points: number;
  ai_model_used: string;
  processing_time_ms: number | null;
  created_at: string;
}

export interface SubmissionWithFeedback {
  submission: Submission;
  feedback: Feedback | null;
}

export interface LeaderboardEntry {
  rank: number | null;
  user_id: number;
  full_name: string;
  github_username: string | null;
  total_points: number;
  submission_count: number;
  average_score: number;
  updated_at: string | null;
}

export interface DashboardStats {
  total_submissions: number;
  completed_submissions: number;
  average_score: number;
  total_points: number;
  rank: number | null;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}
