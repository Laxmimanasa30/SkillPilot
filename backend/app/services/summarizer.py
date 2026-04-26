"""Build the human-facing summary (headline, narrative, strengths, gaps).

LLM-augmented when a key is configured; deterministic fallback otherwise.
The fallback is intentionally specific (uses real numbers from the
scorer) so the demo mode doesn't feel like generic boilerplate.
"""
from __future__ import annotations

from ..models.schemas import AssessmentSummary, SkillScore
from .llm import get_llm_client
from .scorer import fit_score, overall_score


def _build_strengths(skills: list[SkillScore], limit: int = 4) -> list[str]:
    sorted_skills = sorted(
        [s for s in skills if s.proficiency >= 0.6],
        key=lambda s: (-s.proficiency, -s.confidence),
    )
    return [
        f"{s.name} — proficiency {int(s.proficiency * 100)}%, confidence {int(s.confidence * 100)}%"
        for s in sorted_skills[:limit]
    ]


def _build_gaps(skills: list[SkillScore], limit: int = 4) -> list[str]:
    gaps = sorted(
        [s for s in skills if s.in_jd and s.proficiency < 0.55],
        key=lambda s: (
            {"core": 0, "required": 1, "preferred": 2, "nice_to_have": 3}[s.importance],
            s.proficiency,
        ),
    )
    return [
        f"{s.name} — only {int(s.proficiency * 100)}% proficiency for a {s.importance.replace('_', ' ')} skill"
        for s in gaps[:limit]
    ]


def _build_risks(skills: list[SkillScore], limit: int = 3) -> list[str]:
    risks: list[str] = []
    for s in skills:
        if s.in_jd and s.confidence < 0.45:
            risks.append(
                f"Confidence is only {int(s.confidence * 100)}% on {s.name} — needs verification"
            )
    return risks[:limit]


def _deterministic_narrative(
    skills: list[SkillScore], overall: float, fit: float, target_role: str | None
) -> str:
    role = target_role or "the target role"
    in_jd = [s for s in skills if s.in_jd]
    strong = [s for s in in_jd if s.proficiency >= 0.7]
    weak = [s for s in in_jd if s.proficiency < 0.45]
    pieces = [
        f"Overall proficiency sits at {overall:.0f}/100 with a fit score of {fit:.0f}/100 for {role}.",
    ]
    if strong:
        pieces.append(
            "Strong on " + ", ".join(s.name for s in strong[:3]) + "."
        )
    if weak:
        pieces.append(
            "Weakest required skills: " + ", ".join(s.name for s in weak[:3]) + "."
        )
    pieces.append(
        "The plan focuses on closing the highest-importance gaps first, then layering on adjacent skills."
    )
    return " ".join(pieces)


def _deterministic_headline(overall: float, fit: float, target_role: str | None) -> str:
    role = target_role or "the role"
    if fit >= 80:
        return f"Strong fit for {role}"
    if fit >= 60:
        return f"Promising fit for {role} with focused upskilling"
    if fit >= 40:
        return f"Partial fit for {role} — meaningful gaps to close"
    return f"Early-stage fit for {role} — structured plan recommended"


def build_summary(
    skills: list[SkillScore],
    *,
    target_role: str | None = None,
    job_description: str = "",
) -> AssessmentSummary:
    overall = overall_score(skills)
    fit = fit_score(skills)
    strengths = _build_strengths(skills)
    gaps = _build_gaps(skills)
    risks = _build_risks(skills)
    headline = _deterministic_headline(overall, fit, target_role)
    narrative = _deterministic_narrative(skills, overall, fit, target_role)

    client = get_llm_client()
    if client.provider != "mock" and skills:
        try:
            payload = client.generate_json(
                system=(
                    "You are SkillPilot. Given a set of skill scores and a JD, "
                    "produce a tight, candid assessment for the candidate. Reply with strict JSON: "
                    "{\"headline\": string (max 90 chars), \"narrative\": string (max 600 chars), "
                    "\"strengths\": string[], \"gaps\": string[], \"risks\": string[]}"
                ),
                user=(
                    f"Target role: {target_role}\n"
                    f"Overall: {overall}\nFit: {fit}\n"
                    f"Skills: {[s.model_dump() for s in skills]}\n"
                    f"JD: {job_description[:1500]}"
                ),
                fallback={
                    "headline": headline,
                    "narrative": narrative,
                    "strengths": strengths,
                    "gaps": gaps,
                    "risks": risks,
                },
                temperature=0.3,
                max_tokens=600,
            )
            headline = payload.get("headline", headline) or headline
            narrative = payload.get("narrative", narrative) or narrative
            strengths = payload.get("strengths", strengths) or strengths
            gaps = payload.get("gaps", gaps) or gaps
            risks = payload.get("risks", risks) or risks
        except Exception:  # pragma: no cover
            pass

    return AssessmentSummary(
        overall_score=overall,
        fit_score=fit,
        strengths=strengths,
        gaps=gaps,
        risks=risks,
        headline=headline,
        narrative=narrative,
    )
