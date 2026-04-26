"""Tests for the learning plan generator."""
from __future__ import annotations

from app.services.planner import generate_plan
from app.services.scorer import ScoreInputs, score_skills


JD = (
    "AI Engineer wanted. Required: Python, LLMs / GenAI, RAG, embeddings, "
    "vector databases, FastAPI, Docker. Nice to have: AWS, MLOps."
)
RESUME = (
    "Backend engineer with strong Python and FastAPI. Built REST APIs and "
    "wrote pytest suites. Some Docker exposure."
)


def _skills():
    return score_skills(ScoreInputs(job_description=JD, resume=RESUME))


def test_plan_targets_gaps_first() -> None:
    plan = generate_plan(_skills(), horizon_days=14, weekly_hours_target=8.0)
    skill_names = {
        task.skill_name
        for milestone in plan.milestones
        for task in milestone.tasks
    }
    # We expect plan to focus on the AI gaps from the JD.
    assert any(name in skill_names for name in {"LLMs / GenAI", "Retrieval-Augmented Generation", "Embeddings"})


def test_plan_contains_resources_with_urls() -> None:
    plan = generate_plan(_skills())
    has_resource = False
    for milestone in plan.milestones:
        for task in milestone.tasks:
            for resource in task.resources:
                assert resource.url.startswith("http")
                has_resource = True
    assert has_resource


def test_plan_respects_horizon() -> None:
    plan_7 = generate_plan(_skills(), horizon_days=7, weekly_hours_target=5)
    plan_30 = generate_plan(_skills(), horizon_days=30, weekly_hours_target=8)
    assert plan_7.horizon_days == 7
    assert plan_30.horizon_days == 30
    assert len(plan_30.milestones) >= len(plan_7.milestones)


def test_plan_includes_adjacent_skills() -> None:
    plan = generate_plan(_skills(), horizon_days=30)
    assert plan.adjacent_skill_ids  # should suggest at least one adjacent skill


def test_plan_summary_is_meaningful() -> None:
    plan = generate_plan(_skills(), horizon_days=14)
    assert len(plan.summary) > 30
    assert "h" in plan.summary  # mentions hours
