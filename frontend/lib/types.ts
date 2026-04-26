// Mirrored from backend/app/models/schemas.py — keep in sync.

export type ExperienceLevel = "junior" | "mid" | "senior" | "lead";
export type SkillImportance = "nice_to_have" | "preferred" | "required" | "core";
export type ConfidenceBand = "low" | "medium" | "high";
export type ResourceType = "docs" | "course" | "tutorial" | "exercise" | "video" | "book";
export type Difficulty = "beginner" | "intermediate" | "advanced";
export type Horizon = 7 | 14 | 30;

export interface EvidenceSnippet {
  text: string;
  source: "resume" | "jd" | "interview";
  weight: number;
}

export interface SkillScore {
  skill_id: string;
  name: string;
  category: string;
  importance: SkillImportance;
  proficiency: number;
  confidence: number;
  confidence_band: ConfidenceBand;
  in_jd: boolean;
  in_resume: boolean;
  evidence: EvidenceSnippet[];
  rationale: string;
}

export interface InterviewQuestion {
  id: string;
  skill_id: string;
  skill_name: string;
  question: string;
  rationale: string;
  answered: boolean;
  answer: string | null;
  quality_score: number | null;
}

export interface LearningResource {
  id: string;
  title: string;
  type: ResourceType;
  url: string;
  duration_hours: number;
  difficulty: Difficulty;
  skill_tags: string[];
  reason: string;
}

export interface LearningTask {
  skill_id: string;
  skill_name: string;
  focus: "foundation" | "depth" | "application";
  estimated_hours: number;
  resources: LearningResource[];
  rationale: string;
}

export interface LearningMilestone {
  week: number;
  title: string;
  summary: string;
  tasks: LearningTask[];
  estimated_hours: number;
}

export interface LearningPlan {
  horizon_days: Horizon;
  total_hours: number;
  weekly_hours_target: number;
  milestones: LearningMilestone[];
  adjacent_skill_ids: string[];
  summary: string;
}

export interface AssessmentSummary {
  overall_score: number;
  fit_score: number;
  strengths: string[];
  gaps: string[];
  risks: string[];
  headline: string;
  narrative: string;
}

export interface AssessmentSession {
  id: string;
  created_at: string;
  job_description: string;
  resume: string;
  experience_level: ExperienceLevel;
  target_role: string | null;
  skills: SkillScore[];
  summary: AssessmentSummary;
  questions: InterviewQuestion[];
  learning_plan: LearningPlan | null;
  demo_mode: boolean;
  provider: string;
}

export interface AssessmentCreateResponse {
  session: AssessmentSession;
  next_questions: InterviewQuestion[];
}

export interface FollowUpResponse {
  session: AssessmentSession;
  next_questions: InterviewQuestion[];
}

export interface SampleResponse {
  id: string;
  label: string;
  experience_level: ExperienceLevel;
  target_role: string | null;
  job_description: string;
  resume: string;
}

export interface HealthResponse {
  status: "ok";
  provider: string;
  demo_mode: boolean;
  skill_count: number;
  resource_count: number;
}
