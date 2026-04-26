"""Adaptive interview question engine.

Picks at most 5–7 questions for the skills where the model is most
uncertain *and* which matter most for the role. When an LLM is
available we use it to generate a sharper, scenario-style question; in
demo mode we use a deterministic template that still produces a useful
prompt.

Answer grading is also hybrid: deterministic heuristics by default, LLM
upgrade when available.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from typing import Iterable

from ..models.schemas import InterviewQuestion, SkillScore
from .llm import LLMClient, get_llm_client
from .normalizer import detect_depth_signals
from .taxonomy import load_skills

log = logging.getLogger(__name__)

MAX_QUESTIONS = 6


def _question_priority(skill: SkillScore) -> tuple[float, float]:
    """Sort key — lower is asked first."""
    importance_weight = {
        "core": 0.0,
        "required": 0.2,
        "preferred": 0.6,
        "nice_to_have": 1.0,
    }[skill.importance]
    # We prefer to ask about skills that:
    #  * matter for the role (low importance_weight),
    #  * we are uncertain about (low confidence).
    return (importance_weight, skill.confidence)


def select_skills_to_probe(skills: list[SkillScore], max_questions: int = MAX_QUESTIONS) -> list[SkillScore]:
    candidates = [s for s in skills if s.in_jd and s.confidence < 0.75]
    candidates.sort(key=_question_priority)
    if len(candidates) >= max_questions:
        return candidates[:max_questions]

    # Fill with high-importance skills not yet covered.
    seen = {s.skill_id for s in candidates}
    backup = [s for s in skills if s.in_jd and s.skill_id not in seen]
    backup.sort(key=_question_priority)
    return (candidates + backup)[:max_questions]


def _template_question(skill: SkillScore) -> str:
    skills_map = load_skills()
    skill_obj = skills_map.get(skill.skill_id)
    depth = skill_obj.depth_signals[0] if skill_obj and skill_obj.depth_signals else "performance"
    return (
        f"Walk me through a real situation where you used {skill.name} in production. "
        f"Focus on a tricky moment — for example around {depth} — what trade-offs did "
        f"you weigh, and what would you do differently next time?"
    )


def _llm_generate_question(client: LLMClient, skill: SkillScore) -> str:
    if client.provider == "mock":
        return _template_question(skill)

    system = (
        "You are SkillPilot, an expert technical interviewer. "
        "Given a skill and what we already know, write ONE short, scenario-based "
        "follow-up question (max 2 sentences) that will reveal real depth, not trivia. "
        "Avoid yes/no questions. Avoid asking the candidate to define terms."
    )
    user = (
        f"Skill: {skill.name}\n"
        f"Importance for role: {skill.importance}\n"
        f"Current proficiency estimate: {skill.proficiency:.2f}\n"
        f"Current confidence: {skill.confidence:.2f}\n"
        f"Existing evidence: {[e.text for e in skill.evidence[:2]]}\n\n"
        "Return ONLY the question text."
    )
    try:
        result = client.generate_text(system, user, temperature=0.4, max_tokens=160)
        text = result.text.strip().strip('"').strip()
        if text and len(text) < 400:
            return text
    except Exception as exc:  # pragma: no cover - network errors
        log.warning("LLM question generation failed: %s", exc)
    return _template_question(skill)


def build_questions(
    skills: list[SkillScore],
    *,
    already_asked: Iterable[str] = (),
    max_questions: int = MAX_QUESTIONS,
) -> list[InterviewQuestion]:
    """Select skills to probe and produce ``InterviewQuestion`` objects."""
    asked = set(already_asked)
    targets = [s for s in select_skills_to_probe(skills, max_questions=max_questions) if s.skill_id not in asked]
    if not targets:
        return []

    client = get_llm_client()
    questions: list[InterviewQuestion] = []
    for skill in targets:
        question_text = _llm_generate_question(client, skill)
        questions.append(
            InterviewQuestion(
                id=str(uuid.uuid4()),
                skill_id=skill.skill_id,
                skill_name=skill.name,
                question=question_text,
                rationale=(
                    f"Confidence is {skill.confidence:.0%} and the role treats this as "
                    f"{skill.importance.replace('_', ' ')} — clarifying it sharpens the assessment."
                ),
            )
        )
    return questions


# ---------------------------------------------------------------------------
# Answer grading
# ---------------------------------------------------------------------------


_FILLER_RE = re.compile(r"\b(idk|i don't know|not sure|maybe|i guess)\b", re.IGNORECASE)
_STRONG_RE = re.compile(
    r"\b(production|scale|trade[- ]?off|measured|profiled|optimi[sz]ed|architected|owned|led)\b",
    re.IGNORECASE,
)


def _heuristic_quality(skill: SkillScore, answer: str) -> float:
    """Return a 0..1 quality score using simple, transparent heuristics."""
    text = (answer or "").strip()
    if not text:
        return 0.0
    if _FILLER_RE.search(text):
        return 0.15

    word_count = len(text.split())
    length_score = min(word_count / 80.0, 1.0)  # 80+ words → full credit on length

    depth_signals = detect_depth_signals(text, skill.skill_id)
    depth_score = min(len(depth_signals) / 3.0, 1.0)

    keyword_score = 1.0 if skill.name.lower() in text.lower() else 0.4
    strong_score = min(len(_STRONG_RE.findall(text)) / 2.0, 1.0)

    quality = (
        0.30 * length_score
        + 0.30 * depth_score
        + 0.20 * keyword_score
        + 0.20 * strong_score
    )
    return round(max(0.05, min(quality, 0.95)), 3)


def grade_answer(skill: SkillScore, answer: str) -> float:
    """Grade an answer's quality on a 0..1 scale.

    Always falls back to heuristics if the LLM fails or returns junk.
    """
    heuristic = _heuristic_quality(skill, answer)
    client = get_llm_client()
    if client.provider == "mock" or not answer.strip():
        return heuristic

    system = (
        "You are SkillPilot's interview rubric. Grade the candidate's answer "
        "for the given skill on a 0.0–1.0 scale of demonstrated depth. "
        "Reply with strict JSON like {\"score\": 0.62, \"reason\": \"…\"}."
    )
    user = (
        f"Skill: {skill.name}\n"
        f"Importance: {skill.importance}\n"
        f"Question context (existing evidence): "
        f"{[e.text for e in skill.evidence[:2]]}\n"
        f"Candidate answer:\n{answer}\n"
    )
    fallback = {"score": heuristic, "reason": "Heuristic fallback."}
    payload = client.generate_json(system, user, fallback=fallback, temperature=0.1, max_tokens=200)
    score = payload.get("score", heuristic)
    try:
        score = float(score)
    except (TypeError, ValueError):
        score = heuristic
    return round(max(0.0, min(1.0, score)), 3)


def question_for_skill_id(questions: list[InterviewQuestion], skill_id: str) -> InterviewQuestion | None:
    for q in questions:
        if q.skill_id == skill_id:
            return q
    return None


def question_by_id(questions: list[InterviewQuestion], question_id: str) -> InterviewQuestion | None:
    for q in questions:
        if q.id == question_id:
            return q
    return None


__all__ = [
    "MAX_QUESTIONS",
    "build_questions",
    "grade_answer",
    "question_by_id",
    "question_for_skill_id",
    "select_skills_to_probe",
]


# Silence the lint warning that ``json`` is imported but unused in some
# branches — it is used implicitly by ``LLMClient.generate_json``.
_ = json
