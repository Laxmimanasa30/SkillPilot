"""Deterministic skill normalization.

Turns free-form text (resume / JD) into a structured set of canonical
skill mentions with surrounding evidence snippets. This is the bedrock of
the scoring engine — even when the LLM is unavailable, we can produce a
useful assessment from these signals alone.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .taxonomy import Skill, load_skills

# Word characters used to ensure we match whole tokens not substrings.
# We deliberately drop "." from the boundary set so a skill that ends a
# sentence (e.g. "I use FastAPI.") still matches. We keep digits and
# common identifier characters so "python" doesn't match inside "pythonic".
_WORD_BOUNDARY = r"(?<![A-Za-z0-9_+#])"
_WORD_BOUNDARY_END = r"(?![A-Za-z0-9_+#])"


@dataclass
class SkillMention:
    skill_id: str
    name: str
    matched_term: str
    snippet: str
    position: int


@dataclass
class NormalizedDocument:
    text: str
    mentions: list[SkillMention] = field(default_factory=list)

    @property
    def skill_ids(self) -> set[str]:
        return {m.skill_id for m in self.mentions}

    def evidence_for(self, skill_id: str) -> list[SkillMention]:
        return [m for m in self.mentions if m.skill_id == skill_id]


def _build_pattern(term: str) -> re.Pattern[str]:
    """Build a tolerant regex for a skill term.

    We allow common separators between words ("react js", "react.js",
    "react-js") and ignore case. Special characters in the term are
    escaped so things like ``c++`` and ``ci/cd`` work correctly.
    """
    parts = [re.escape(p) for p in term.split() if p]
    if not parts:
        return re.compile(r"$^")
    joined = r"[ \-_./]?".join(parts)
    pattern = f"{_WORD_BOUNDARY}{joined}{_WORD_BOUNDARY_END}"
    return re.compile(pattern, re.IGNORECASE)


def _snippet(text: str, start: int, end: int, span: int = 70) -> str:
    left = max(0, start - span)
    right = min(len(text), end + span)
    snippet = text[left:right].strip()
    snippet = re.sub(r"\s+", " ", snippet)
    if left > 0:
        snippet = f"…{snippet}"
    if right < len(text):
        snippet = f"{snippet}…"
    return snippet


def normalize_text(text: str) -> NormalizedDocument:
    """Find every canonical skill mention in `text`."""
    if not text:
        return NormalizedDocument(text=text or "")

    skills: dict[str, Skill] = load_skills()
    mentions: list[SkillMention] = []
    seen: set[tuple[str, int]] = set()

    for skill in skills.values():
        for term in skill.all_terms:
            pattern = _build_pattern(term)
            for match in pattern.finditer(text):
                key = (skill.id, match.start())
                if key in seen:
                    continue
                seen.add(key)
                mentions.append(
                    SkillMention(
                        skill_id=skill.id,
                        name=skill.name,
                        matched_term=match.group(0),
                        snippet=_snippet(text, match.start(), match.end()),
                        position=match.start(),
                    )
                )

    mentions.sort(key=lambda m: m.position)
    return NormalizedDocument(text=text, mentions=mentions)


def detect_depth_signals(text: str, skill_id: str) -> list[str]:
    """Return depth signals for the given skill that appear in the text."""
    skills = load_skills()
    if skill_id not in skills:
        return []
    text_lower = text.lower()
    found: list[str] = []
    for signal in skills[skill_id].depth_signals:
        if signal.lower() in text_lower:
            found.append(signal)
    return found


def detect_recency(text: str, skill_id: str) -> bool:
    """Heuristic: is the skill mentioned alongside a recent year (>= 2022)?"""
    skills = load_skills()
    if skill_id not in skills:
        return False
    skill = skills[skill_id]
    text_lower = text.lower()
    pattern_terms = "|".join(re.escape(t) for t in skill.all_terms)
    if not pattern_terms:
        return False
    nearby = re.compile(
        rf"({pattern_terms}).{{0,200}}(20(2[2-9]|3\d)|present|current)",
        re.IGNORECASE | re.DOTALL,
    )
    return bool(nearby.search(text_lower))
