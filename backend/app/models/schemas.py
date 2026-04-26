"""Typed API contracts shared between the FastAPI backend and the Next.js client."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

ExperienceLevel = Literal["junior", "mid", "senior", "lead"]
SkillImportance = Literal["nice_to_have", "preferred", "required", "core"]
ConfidenceBand = Literal["low", "medium", "high"]
ResourceType = Literal["docs", "course", "tutorial", "exercise", "video", "book"]
Difficulty = Literal["beginner", "intermediate", "advanced"]


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------


class AssessmentCreateRequest(BaseModel):
    job_description: str = Field(..., min_length=20, description="Raw JD text")
    resume: str = Field(..., min_length=20, description="Raw resume text")
    experience_level: ExperienceLevel = "mid"
    target_role: str | None = None
    demo: bool = False  # force demo/mock outputs even if a key is configured


class AnswerSubmission(BaseModel):
    question_id: str
    answer: str = Field(..., min_length=1)


class FollowUpRequest(BaseModel):
    session_id: str
    answers: list[AnswerSubmission] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Skill graph & evidence
# ---------------------------------------------------------------------------


class EvidenceSnippet(BaseModel):
    text: str
    source: Literal["resume", "jd", "interview"] = "resume"
    weight: float = 0.0


class SkillScore(BaseModel):
    skill_id: str
    name: str
    category: str
    importance: SkillImportance = "preferred"
    proficiency: float = Field(0.0, ge=0.0, le=1.0)
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    confidence_band: ConfidenceBand = "low"
    in_jd: bool = False
    in_resume: bool = False
    evidence: list[EvidenceSnippet] = Field(default_factory=list)
    rationale: str = ""


# ---------------------------------------------------------------------------
# Adaptive interview
# ---------------------------------------------------------------------------


class InterviewQuestion(BaseModel):
    id: str
    skill_id: str
    skill_name: str
    question: str
    rationale: str
    answered: bool = False
    answer: str | None = None
    quality_score: float | None = None  # 0..1


# ---------------------------------------------------------------------------
# Learning plan
# ---------------------------------------------------------------------------


class LearningResource(BaseModel):
    id: str
    title: str
    type: ResourceType
    url: str
    duration_hours: float
    difficulty: Difficulty
    skill_tags: list[str]
    reason: str


class LearningTask(BaseModel):
    skill_id: str
    skill_name: str
    focus: Literal["foundation", "depth", "application"]
    estimated_hours: float
    resources: list[LearningResource]
    rationale: str


class LearningMilestone(BaseModel):
    week: int
    title: str
    summary: str
    tasks: list[LearningTask]
    estimated_hours: float


class LearningPlan(BaseModel):
    horizon_days: Literal[7, 14, 30] = 14
    total_hours: float
    weekly_hours_target: float
    milestones: list[LearningMilestone]
    adjacent_skill_ids: list[str]
    summary: str


# ---------------------------------------------------------------------------
# Assessment results
# ---------------------------------------------------------------------------


class AssessmentSummary(BaseModel):
    overall_score: float = Field(..., ge=0.0, le=100.0)
    fit_score: float = Field(..., ge=0.0, le=100.0)
    strengths: list[str]
    gaps: list[str]
    risks: list[str]
    headline: str
    narrative: str


class AssessmentSession(BaseModel):
    id: str
    created_at: datetime
    job_description: str
    resume: str
    experience_level: ExperienceLevel
    target_role: str | None = None
    skills: list[SkillScore]
    summary: AssessmentSummary
    questions: list[InterviewQuestion]
    learning_plan: LearningPlan | None = None
    demo_mode: bool = False
    provider: str = "mock"


# ---------------------------------------------------------------------------
# API responses
# ---------------------------------------------------------------------------


class AssessmentCreateResponse(BaseModel):
    session: AssessmentSession
    next_questions: list[InterviewQuestion]


class FollowUpResponse(BaseModel):
    session: AssessmentSession
    next_questions: list[InterviewQuestion]


class LearningPlanRequest(BaseModel):
    session_id: str
    horizon_days: Literal[7, 14, 30] = 14
    weekly_hours_target: float = 8.0


class LearningPlanResponse(BaseModel):
    session_id: str
    plan: LearningPlan


class SampleResponse(BaseModel):
    id: str
    label: str
    experience_level: ExperienceLevel
    target_role: str | None
    job_description: str
    resume: str


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    provider: str
    demo_mode: bool
    skill_count: int
    resource_count: int
