"""Hybrid skill scoring engine.

For every skill that appears in either the JD or the resume we produce a
``SkillScore`` containing:

* ``proficiency`` — 0..1 estimate of how strong the candidate is.
* ``confidence`` — 0..1 estimate of how *sure* we are of the proficiency.
* ``importance`` — how important is the skill for this role (driven by JD).
* ``evidence`` — the actual snippets that informed the score, so the UI
  can show the user exactly *why* we said what we did.
* ``rationale`` — a short natural-language explanation of the score.

The scorer is purely deterministic. The LLM is layered on top by the
orchestrator to enrich rationales — never to invent skills.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..models.schemas import EvidenceSnippet, SkillImportance, SkillScore
from .normalizer import (
    NormalizedDocument,
    detect_depth_signals,
    detect_recency,
    normalize_text,
)
from .parser import jd_section_for
from .taxonomy import load_skills

_IMPORTANCE_BY_SECTION: dict[str, SkillImportance] = {
    "core": "core",
    "required": "required",
    "preferred": "preferred",
    "nice_to_have": "nice_to_have",
}

# Mapping from importance to numeric weight used by the overall fit score.
_IMPORTANCE_WEIGHT: dict[SkillImportance, float] = {
    "core": 1.0,
    "required": 0.9,
    "preferred": 0.6,
    "nice_to_have": 0.3,
}


_EXPERIENCE_BASELINE = {
    "junior": 0.35,
    "mid": 0.50,
    "senior": 0.65,
    "lead": 0.70,
}


@dataclass
class ScoreInputs:
    job_description: str
    resume: str
    experience_level: str = "mid"


def _confidence_band(value: float) -> str:
    if value >= 0.7:
        return "high"
    if value >= 0.4:
        return "medium"
    return "low"


def _importance_for_skill(jd_doc: NormalizedDocument, skill_id: str) -> SkillImportance:
    """Derive the importance band from the JD for a single skill.

    A skill is `core` if it appears multiple times in the JD or in a
    `required`/`must have` section, otherwise it falls into the section
    we detected. If it isn't in the JD at all it is `nice_to_have`.
    """
    mentions = jd_doc.evidence_for(skill_id)
    if not mentions:
        return "nice_to_have"
    sections = [jd_section_for(jd_doc.text, m.position) for m in mentions]
    if "required" in sections and len(mentions) >= 2:
        return "core"
    if "required" in sections:
        return "required"
    if "nice_to_have" in sections and "preferred" not in sections:
        return "nice_to_have"
    return "preferred"


def _proficiency_for(
    skill_id: str,
    resume_doc: NormalizedDocument,
    experience_level: str,
) -> tuple[float, float, list[EvidenceSnippet]]:
    """Estimate proficiency + confidence for a single skill from the resume."""
    mentions = resume_doc.evidence_for(skill_id)
    skills = load_skills()
    skill = skills.get(skill_id)
    if not skill:
        return 0.0, 0.0, []

    if not mentions:
        return 0.0, 0.0, []

    # Base from raw mention count (saturating).
    mention_count = len(mentions)
    base = min(0.45 + 0.10 * (mention_count - 1), 0.75)

    # Depth signals — words like "asyncio", "metaclass", "rebase".
    depth_signals = detect_depth_signals(resume_doc.text, skill_id)
    depth_boost = min(0.05 * len(depth_signals), 0.20)

    # Recency.
    recency_boost = 0.05 if detect_recency(resume_doc.text, skill_id) else 0.0

    # Experience level baseline tilts uncertain calls slightly.
    baseline = _EXPERIENCE_BASELINE.get(experience_level, 0.5)
    experience_pull = (baseline - 0.5) * 0.05  # tiny pull, not dominant.

    proficiency = max(0.0, min(1.0, base + depth_boost + recency_boost + experience_pull))

    # Confidence rises with mentions and depth signals.
    confidence = 0.30 + 0.10 * mention_count + 0.08 * len(depth_signals)
    if recency_boost:
        confidence += 0.05
    confidence = min(confidence, 0.85)  # leave headroom — interview can push higher.

    evidence = [
        EvidenceSnippet(text=m.snippet, source="resume", weight=0.6 + 0.05 * idx)
        for idx, m in enumerate(mentions[:4])
    ]
    if depth_signals:
        evidence.append(
            EvidenceSnippet(
                text=f"Depth signals detected: {', '.join(depth_signals[:5])}",
                source="resume",
                weight=0.4,
            )
        )
    return proficiency, confidence, evidence


def _rationale(
    skill_name: str,
    proficiency: float,
    confidence: float,
    in_jd: bool,
    in_resume: bool,
    evidence_count: int,
    depth_count: int,
) -> str:
    parts: list[str] = []
    if in_resume and in_jd:
        parts.append(f"{skill_name} appears in both the JD and the resume.")
    elif in_resume:
        parts.append(f"{skill_name} appears in the resume but not in the JD.")
    elif in_jd:
        parts.append(f"{skill_name} is required by the JD but not found in the resume.")
    else:
        parts.append(f"{skill_name} was not detected in either document.")

    if evidence_count:
        parts.append(f"{evidence_count} resume snippet(s) reference it.")
    if depth_count:
        parts.append(f"{depth_count} depth signal(s) detected.")

    if proficiency >= 0.7:
        parts.append("Proficiency looks strong.")
    elif proficiency >= 0.45:
        parts.append("Proficiency looks moderate.")
    elif proficiency > 0:
        parts.append("Proficiency looks light — would benefit from a follow-up question.")
    else:
        parts.append("No proficiency evidence yet.")

    if confidence < 0.4:
        parts.append("Confidence is low — recommend asking a clarifying question.")
    elif confidence < 0.7:
        parts.append("Confidence is moderate.")
    else:
        parts.append("Confidence is high.")

    return " ".join(parts)


def score_skills(inputs: ScoreInputs) -> list[SkillScore]:
    """Score every skill that appears in either document."""
    jd_doc = normalize_text(inputs.job_description)
    resume_doc = normalize_text(inputs.resume)
    skills = load_skills()

    candidate_ids = jd_doc.skill_ids | resume_doc.skill_ids

    scored: list[SkillScore] = []
    for skill_id in candidate_ids:
        skill = skills.get(skill_id)
        if not skill:
            continue
        in_jd = skill_id in jd_doc.skill_ids
        in_resume = skill_id in resume_doc.skill_ids

        importance = (
            _importance_for_skill(jd_doc, skill_id)
            if in_jd
            else "nice_to_have"
        )
        proficiency, confidence, evidence = _proficiency_for(
            skill_id, resume_doc, inputs.experience_level
        )

        # JD evidence: include up to two snippets from the JD too.
        for jd_mention in jd_doc.evidence_for(skill_id)[:2]:
            evidence.append(
                EvidenceSnippet(text=jd_mention.snippet, source="jd", weight=0.5)
            )

        depth_count = len(detect_depth_signals(resume_doc.text, skill_id))
        scored.append(
            SkillScore(
                skill_id=skill_id,
                name=skill.name,
                category=skill.category,
                importance=importance,
                proficiency=round(proficiency, 3),
                confidence=round(confidence, 3),
                confidence_band=_confidence_band(confidence),
                in_jd=in_jd,
                in_resume=in_resume,
                evidence=evidence,
                rationale=_rationale(
                    skill.name,
                    proficiency,
                    confidence,
                    in_jd=in_jd,
                    in_resume=in_resume,
                    evidence_count=len(resume_doc.evidence_for(skill_id)),
                    depth_count=depth_count,
                ),
            )
        )

    # Stable, useful ordering: importance desc, then proficiency desc.
    importance_rank: dict[SkillImportance, int] = {
        "core": 0,
        "required": 1,
        "preferred": 2,
        "nice_to_have": 3,
    }
    scored.sort(key=lambda s: (importance_rank[s.importance], -s.proficiency, s.name))
    return scored


def apply_interview_answer(
    skill: SkillScore,
    quality: float,
    answer_text: str,
) -> SkillScore:
    """Update a skill score with the result of an interview answer."""
    quality = max(0.0, min(1.0, quality))

    # Move proficiency toward the answer quality (weighted average).
    new_proficiency = round(0.55 * skill.proficiency + 0.45 * quality, 3)

    # Confidence bumps up regardless — we now have an interview signal.
    new_confidence = round(min(0.95, skill.confidence + 0.20 + 0.10 * quality), 3)

    new_evidence = list(skill.evidence)
    new_evidence.append(
        EvidenceSnippet(
            text=f"Interview answer (quality {quality:.2f}): {answer_text[:200]}",
            source="interview",
            weight=0.7,
        )
    )

    return skill.model_copy(
        update={
            "proficiency": new_proficiency,
            "confidence": new_confidence,
            "confidence_band": _confidence_band(new_confidence),
            "evidence": new_evidence,
            "rationale": skill.rationale
            + f" Updated after interview (Δproficiency={new_proficiency - skill.proficiency:+.2f}).",
        }
    )


# ---------------------------------------------------------------------------
# Aggregate scores
# ---------------------------------------------------------------------------


def overall_score(skills: list[SkillScore]) -> float:
    """A simple, interpretable 0..100 overall proficiency estimate.

    Weighted average of proficiency by importance.
    """
    if not skills:
        return 0.0
    weights = [_IMPORTANCE_WEIGHT[s.importance] for s in skills]
    total = sum(weights)
    if total == 0:
        return 0.0
    score = sum(s.proficiency * w for s, w in zip(skills, weights)) / total
    return round(100 * score, 1)


def fit_score(skills: list[SkillScore]) -> float:
    """How well the candidate fits the JD specifically.

    Only skills mentioned in the JD count. Confidence acts as a small
    penalty so a high proficiency we are unsure about is worth less.
    """
    jd_skills = [s for s in skills if s.in_jd]
    if not jd_skills:
        return overall_score(skills)
    weights = [_IMPORTANCE_WEIGHT[s.importance] for s in jd_skills]
    total = sum(weights)
    if total == 0:
        return 0.0
    weighted = 0.0
    for s, w in zip(jd_skills, weights):
        confidence_factor = 0.7 + 0.3 * s.confidence
        weighted += s.proficiency * w * confidence_factor
    return round(100 * weighted / total, 1)
