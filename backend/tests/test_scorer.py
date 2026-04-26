"""Tests for the scoring engine."""
from __future__ import annotations

from app.services.scorer import (
    ScoreInputs,
    apply_interview_answer,
    fit_score,
    overall_score,
    score_skills,
)


JD = (
    "We need a backend engineer with strong Python, FastAPI and Postgres. "
    "Required: REST APIs, Docker, pytest. Nice to have: AWS, Kafka."
)
RESUME = (
    "5 years of Python and FastAPI in production. Built REST APIs on top of "
    "Postgres with proper indexing. Wrote pytest suites with high coverage. "
    "Some Docker (basic). 2023 - present at Acme."
)


def test_scores_jd_skills_higher_importance() -> None:
    skills = score_skills(ScoreInputs(job_description=JD, resume=RESUME))
    by_id = {s.skill_id: s for s in skills}
    assert "python" in by_id
    assert by_id["python"].in_jd
    assert by_id["python"].in_resume
    assert by_id["python"].importance in {"core", "required", "preferred"}


def test_proficiency_increases_with_evidence() -> None:
    light = score_skills(
        ScoreInputs(job_description=JD, resume="I once used Python.")
    )
    heavy = score_skills(ScoreInputs(job_description=JD, resume=RESUME))
    py_light = next(s for s in light if s.skill_id == "python")
    py_heavy = next(s for s in heavy if s.skill_id == "python")
    assert py_heavy.proficiency > py_light.proficiency


def test_confidence_low_when_skill_only_in_jd() -> None:
    resume = "Built React frontends; familiar with TypeScript."
    skills = score_skills(ScoreInputs(job_description=JD, resume=resume))
    py = next((s for s in skills if s.skill_id == "python"), None)
    assert py is not None
    assert py.in_jd is True
    assert py.in_resume is False
    assert py.proficiency == 0.0
    assert py.confidence == 0.0


def test_apply_interview_answer_updates_scores() -> None:
    skills = score_skills(ScoreInputs(job_description=JD, resume=RESUME))
    py = next(s for s in skills if s.skill_id == "python")
    updated = apply_interview_answer(py, quality=0.9, answer_text="Deep async story…")
    assert updated.proficiency >= py.proficiency
    assert updated.confidence > py.confidence
    assert any(e.source == "interview" for e in updated.evidence)


def test_overall_and_fit_scores_in_range() -> None:
    skills = score_skills(ScoreInputs(job_description=JD, resume=RESUME))
    overall = overall_score(skills)
    fit = fit_score(skills)
    assert 0 <= overall <= 100
    assert 0 <= fit <= 100
    # Strong matching CV should produce a non-trivial fit.
    assert fit > 30
