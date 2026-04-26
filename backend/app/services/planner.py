"""Personalised learning plan generator.

Strategy:

1. Identify the candidate's *gaps* — skills that the role asks for and
   the candidate is weak / uncertain on.
2. Add *adjacent* skills to those gaps so we recommend a coherent
   direction of travel rather than a random list.
3. Order tasks: foundation → depth → application.
4. Pack milestones into weekly buckets given a weekly hours target.
5. Attach curated free resources from the local catalog.
"""
from __future__ import annotations

import logging
from collections import defaultdict
from typing import Iterable, Literal

from ..models.schemas import (
    LearningMilestone,
    LearningPlan,
    LearningResource,
    LearningTask,
    SkillScore,
)
from .taxonomy import Resource, adjacent_skill_ids, load_resources, load_skills

log = logging.getLogger(__name__)

_FOCUS_HOURS: dict[str, float] = {
    "foundation": 4.0,
    "depth": 6.0,
    "application": 5.0,
}

_DIFFICULTY_FOR_FOCUS = {
    "foundation": ("beginner",),
    "depth": ("intermediate", "advanced"),
    "application": ("intermediate",),
}

_REASON_BY_FOCUS = {
    "foundation": "Builds the mental model you'll lean on for everything else.",
    "depth": "Pushes you past surface-level usage so you can answer tough interview questions.",
    "application": "Forces you to apply the skill end-to-end on a small, realistic project.",
}


def _gap_skills(skills: list[SkillScore]) -> list[SkillScore]:
    return sorted(
        [s for s in skills if s.in_jd and (s.proficiency < 0.65 or s.confidence < 0.55)],
        key=lambda s: (
            {"core": 0, "required": 1, "preferred": 2, "nice_to_have": 3}[s.importance],
            s.proficiency,
        ),
    )


def _adjacent_recommendations(gap_ids: Iterable[str], existing_ids: Iterable[str]) -> list[str]:
    """Return adjacent skill ids that aren't already in the user's plan."""
    seen = set(existing_ids)
    recommendations: list[str] = []
    for gid in gap_ids:
        for adj in adjacent_skill_ids(gid):
            if adj in seen:
                continue
            seen.add(adj)
            recommendations.append(adj)
            if len(recommendations) >= 5:
                return recommendations
    return recommendations


def _select_resources(
    skill_id: str,
    focus: Literal["foundation", "depth", "application"],
    limit: int = 2,
) -> list[Resource]:
    resources = load_resources()
    candidates = [r for r in resources.values() if skill_id in r.skill_tags]
    if not candidates:
        return []
    preferred = _DIFFICULTY_FOR_FOCUS[focus]
    candidates.sort(
        key=lambda r: (
            0 if r.difficulty in preferred else 1,
            r.duration_hours,
        )
    )
    return candidates[:limit]


def _resource_to_schema(resource: Resource) -> LearningResource:
    return LearningResource(
        id=resource.id,
        title=resource.title,
        type=resource.type,  # type: ignore[arg-type]
        url=resource.url,
        duration_hours=resource.duration_hours,
        difficulty=resource.difficulty,  # type: ignore[arg-type]
        skill_tags=list(resource.skill_tags),
        reason=resource.reason,
    )


def _build_task(
    skill_id: str,
    focus: Literal["foundation", "depth", "application"],
    proficiency: float,
) -> LearningTask | None:
    skills = load_skills()
    skill = skills.get(skill_id)
    if not skill:
        return None
    resources = _select_resources(skill_id, focus)
    if not resources:
        return None
    estimated = max(1.5, _FOCUS_HOURS[focus] * (1.2 - max(proficiency, 0.0)))
    rationale = (
        f"You're at ~{int(proficiency * 100)}% proficiency on {skill.name}. "
        f"{_REASON_BY_FOCUS[focus]}"
    )
    return LearningTask(
        skill_id=skill_id,
        skill_name=skill.name,
        focus=focus,
        estimated_hours=round(estimated, 1),
        resources=[_resource_to_schema(r) for r in resources],
        rationale=rationale,
    )


def _milestone_title(week: int, focus_skills: list[str]) -> str:
    label = ", ".join(focus_skills[:2]) or "Polish"
    if len(focus_skills) > 2:
        label += f" (+{len(focus_skills) - 2})"
    return f"Week {week}: {label}"


def _pack_into_weeks(
    tasks: list[LearningTask],
    weekly_hours_target: float,
    weeks: int,
) -> list[LearningMilestone]:
    if not tasks:
        return []
    milestones: list[LearningMilestone] = []
    week_idx = 1
    bucket: list[LearningTask] = []
    bucket_hours = 0.0
    for task in tasks:
        if bucket and bucket_hours + task.estimated_hours > weekly_hours_target * 1.15:
            milestones.append(_finalise_week(week_idx, bucket, bucket_hours))
            week_idx += 1
            bucket, bucket_hours = [], 0.0
            if week_idx > weeks:
                break
        bucket.append(task)
        bucket_hours += task.estimated_hours
    if bucket and week_idx <= weeks:
        milestones.append(_finalise_week(week_idx, bucket, bucket_hours))
    return milestones


def _finalise_week(week: int, bucket: list[LearningTask], hours: float) -> LearningMilestone:
    skill_names = [task.skill_name for task in bucket]
    summary_parts: list[str] = []
    foundations = [t.skill_name for t in bucket if t.focus == "foundation"]
    depths = [t.skill_name for t in bucket if t.focus == "depth"]
    applications = [t.skill_name for t in bucket if t.focus == "application"]
    if foundations:
        summary_parts.append(f"Build foundations in {', '.join(foundations)}")
    if depths:
        summary_parts.append(f"Go deep on {', '.join(depths)}")
    if applications:
        summary_parts.append(f"Apply {', '.join(applications)} on a small project")
    summary = ". ".join(summary_parts) + "."
    return LearningMilestone(
        week=week,
        title=_milestone_title(week, skill_names),
        summary=summary,
        tasks=bucket,
        estimated_hours=round(hours, 1),
    )


def generate_plan(
    skills: list[SkillScore],
    *,
    horizon_days: Literal[7, 14, 30] = 14,
    weekly_hours_target: float = 8.0,
) -> LearningPlan:
    weeks = max(1, horizon_days // 7)
    gap_skills = _gap_skills(skills)
    gap_ids = [s.skill_id for s in gap_skills]
    adjacent_ids = _adjacent_recommendations(gap_ids, gap_ids)

    tasks: list[LearningTask] = []

    # Foundations and depth for actual gaps, weakest first.
    for skill in gap_skills:
        if skill.proficiency < 0.4:
            task = _build_task(skill.skill_id, "foundation", skill.proficiency)
            if task:
                tasks.append(task)
        depth_task = _build_task(skill.skill_id, "depth", skill.proficiency)
        if depth_task:
            tasks.append(depth_task)
        application_task = _build_task(skill.skill_id, "application", skill.proficiency)
        if application_task:
            tasks.append(application_task)

    # Adjacent skills as "stretch" learning.
    for adj_id in adjacent_ids:
        adj_task = _build_task(adj_id, "foundation", proficiency=0.0)
        if adj_task:
            tasks.append(adj_task)

    # If there are no gaps at all, recommend application-style tasks for top skills.
    if not tasks and skills:
        for skill in skills[:3]:
            task = _build_task(skill.skill_id, "application", skill.proficiency)
            if task:
                tasks.append(task)

    milestones = _pack_into_weeks(tasks, weekly_hours_target, weeks)
    total_hours = round(sum(m.estimated_hours for m in milestones), 1)

    summary_parts: list[str] = []
    if gap_skills:
        names = ", ".join(s.name for s in gap_skills[:3])
        summary_parts.append(f"Closes top gaps in {names}")
    if adjacent_ids:
        adj_skills = load_skills()
        adj_names = ", ".join(adj_skills[a].name for a in adjacent_ids[:3] if a in adj_skills)
        if adj_names:
            summary_parts.append(f"adds adjacent depth in {adj_names}")
    summary = (
        ". ".join(summary_parts) + f". Roughly {total_hours}h over {weeks} week(s)."
        if summary_parts
        else f"Reinforces strengths over {weeks} week(s) of focused practice."
    )

    return LearningPlan(
        horizon_days=horizon_days,
        total_hours=total_hours,
        weekly_hours_target=weekly_hours_target,
        milestones=milestones,
        adjacent_skill_ids=adjacent_ids,
        summary=summary,
    )


# Group helper used by the API to expose collapsed-by-skill view.
def group_resources_by_skill(plan: LearningPlan) -> dict[str, list[LearningResource]]:
    grouped: dict[str, list[LearningResource]] = defaultdict(list)
    for milestone in plan.milestones:
        for task in milestone.tasks:
            for resource in task.resources:
                grouped[task.skill_name].append(resource)
    return grouped
