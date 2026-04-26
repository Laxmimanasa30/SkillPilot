"""SkillPilot orchestration state machine.

This is intentionally tiny — a hand-rolled state machine over the
session object. It keeps three things in sync as new evidence arrives
(resume + JD upload, then each interview answer):

  ``parsed`` → ``scored`` → ``probed`` → ``summarised`` → ``planned``

Each transition is idempotent so a session can be re-run safely (the
frontend may resubmit answers, etc.).
"""
from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone
from typing import Iterable
from uuid import uuid4

from ..models.schemas import (
    AssessmentSession,
    ExperienceLevel,
    InterviewQuestion,
    LearningPlan,
    SkillScore,
)
from . import interviewer, planner, summarizer
from .llm import get_llm_client
from .scorer import ScoreInputs, apply_interview_answer, score_skills

log = logging.getLogger(__name__)


class SessionStore:
    """Process-local in-memory session store, safe for the FastAPI worker."""

    def __init__(self) -> None:
        self._store: dict[str, AssessmentSession] = {}
        self._lock = threading.Lock()

    def get(self, session_id: str) -> AssessmentSession | None:
        with self._lock:
            return self._store.get(session_id)

    def save(self, session: AssessmentSession) -> AssessmentSession:
        with self._lock:
            self._store[session.id] = session
        return session

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._store.pop(session_id, None)


_store_singleton: SessionStore | None = None


def get_session_store() -> SessionStore:
    global _store_singleton
    if _store_singleton is None:
        _store_singleton = SessionStore()
    return _store_singleton


# ---------------------------------------------------------------------------
# Public orchestration entrypoints
# ---------------------------------------------------------------------------


def create_session(
    *,
    job_description: str,
    resume: str,
    experience_level: ExperienceLevel,
    target_role: str | None,
    demo: bool = False,
) -> AssessmentSession:
    """Run parse → score → summarise → seed questions in one shot."""
    skills = score_skills(
        ScoreInputs(
            job_description=job_description,
            resume=resume,
            experience_level=experience_level,
        )
    )
    summary = summarizer.build_summary(
        skills, target_role=target_role, job_description=job_description
    )
    questions = interviewer.build_questions(skills)
    client = get_llm_client()
    session = AssessmentSession(
        id=str(uuid4()),
        created_at=datetime.now(timezone.utc),
        job_description=job_description,
        resume=resume,
        experience_level=experience_level,
        target_role=target_role,
        skills=skills,
        summary=summary,
        questions=questions,
        learning_plan=None,
        demo_mode=demo or client.provider == "mock",
        provider=client.provider,
    )
    return get_session_store().save(session)


def apply_answers(
    session: AssessmentSession,
    answers: Iterable[tuple[str, str]],
) -> AssessmentSession:
    """Apply ``(question_id, answer)`` pairs and rescore."""
    skills_by_id = {s.skill_id: s for s in session.skills}
    questions = list(session.questions)

    for question_id, answer_text in answers:
        question = interviewer.question_by_id(questions, question_id)
        if not question:
            log.warning("Unknown question_id submitted: %s", question_id)
            continue
        skill = skills_by_id.get(question.skill_id)
        if not skill:
            continue
        quality = interviewer.grade_answer(skill, answer_text)
        skills_by_id[skill.skill_id] = apply_interview_answer(skill, quality, answer_text)
        question.answered = True
        question.answer = answer_text
        question.quality_score = quality

    new_skills = list(skills_by_id.values())
    summary = summarizer.build_summary(
        new_skills,
        target_role=session.target_role,
        job_description=session.job_description,
    )
    next_questions = interviewer.build_questions(
        new_skills,
        already_asked={q.skill_id for q in questions if q.answered},
    )
    # Re-use IDs for any unanswered questions still relevant.
    answered_ids = {q.skill_id for q in questions if q.answered}
    kept_questions = [q for q in questions if q.answered or q.skill_id in answered_ids]
    merged_questions = kept_questions + [
        q for q in next_questions if q.skill_id not in {x.skill_id for x in kept_questions}
    ]

    updated = session.model_copy(
        update={
            "skills": new_skills,
            "summary": summary,
            "questions": merged_questions,
        }
    )
    return get_session_store().save(updated)


def build_plan(
    session: AssessmentSession,
    *,
    horizon_days: int = 14,
    weekly_hours_target: float = 8.0,
) -> tuple[AssessmentSession, LearningPlan]:
    plan = planner.generate_plan(
        session.skills,
        horizon_days=horizon_days,  # type: ignore[arg-type]
        weekly_hours_target=weekly_hours_target,
    )
    updated = session.model_copy(update={"learning_plan": plan})
    get_session_store().save(updated)
    return updated, plan


def get_unanswered_questions(session: AssessmentSession, limit: int = 3) -> list[InterviewQuestion]:
    return [q for q in session.questions if not q.answered][:limit]


def reset_skill_scores(session: AssessmentSession) -> list[SkillScore]:
    """Re-run scoring from scratch (used by tests)."""
    return score_skills(
        ScoreInputs(
            job_description=session.job_description,
            resume=session.resume,
            experience_level=session.experience_level,
        )
    )
