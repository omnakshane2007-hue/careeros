// CareerOS — TypeScript Types

export interface TraceStep {
  step: string;
  agent: string;
  status: 'pending' | 'active' | 'complete' | 'warning' | 'error';
  message: string;
}

export interface CourseRecommendation {
  name: string;
  provider: string;
  type: 'course' | 'certification';
  cost_category: 'free' | 'paid';
  approximate_cost: string;
  url: string;
  relevance_reason: string;
}

export interface CareerRecommendation {
  career_id: string;
  career_name: string;
  compatibility_score: number;
  description: string;
  why_matches: string;
  matched_skills: string[];
  skill_gaps: string[];
  entry_level_roles: string[];
  recommended_courses: CourseRecommendation[];
  coding_intensity: 'none' | 'low' | 'medium' | 'high';
  time_estimate: string;
}

export interface ChatResponse {
  message: string;
  trace: TraceStep[];
  needs_follow_up: boolean;
  follow_up_question: string | null;
  recommendations: CareerRecommendation[];
  updated_profile: Record<string, unknown>;
  stage: 'intake' | 'analyzing' | 'recommendations';
  provider: string;
  error?: string;
}

export interface ChatRequest {
  message: string;
  session_id?: string;
  profile?: Record<string, unknown>;
  conversation_history?: ConversationMessage[];
}

export interface RefineRequest {
  refinement_message: string;
  current_profile: Record<string, unknown>;
  current_recommendations: CareerRecommendation[];
  conversation_history?: ConversationMessage[];
}

export interface ConversationMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export type AppStage = 'landing' | 'chat' | 'analyzing' | 'recommendations';
