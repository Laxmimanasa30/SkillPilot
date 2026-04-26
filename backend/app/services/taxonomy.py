"""Skill + resource catalog loader.

Both files are loaded once at startup and cached. The taxonomy is the
single source of truth for canonical skill names, aliases, adjacency and
depth signals used throughout the scoring pipeline.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ..config import DATA_DIR


@dataclass(frozen=True)
class Skill:
    id: str
    name: str
    category: str
    aliases: tuple[str, ...]
    adjacent: tuple[str, ...]
    depth_signals: tuple[str, ...]

    @property
    def all_terms(self) -> tuple[str, ...]:
        """Canonical name + aliases, lowercased, used for keyword detection."""
        return tuple({self.name.lower(), *(a.lower() for a in self.aliases)})


@dataclass(frozen=True)
class Resource:
    id: str
    title: str
    type: str
    url: str
    duration_hours: float
    skill_tags: tuple[str, ...]
    difficulty: str
    reason: str


def _load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache
def load_skills() -> dict[str, Skill]:
    raw = _load_json(DATA_DIR / "skills.json")
    skills: dict[str, Skill] = {}
    for entry in raw["skills"]:
        skill = Skill(
            id=entry["id"],
            name=entry["name"],
            category=entry["category"],
            aliases=tuple(entry.get("aliases", [])),
            adjacent=tuple(entry.get("adjacent", [])),
            depth_signals=tuple(entry.get("depth_signals", [])),
        )
        skills[skill.id] = skill
    return skills


@lru_cache
def load_resources() -> dict[str, Resource]:
    raw = _load_json(DATA_DIR / "resources.json")
    resources: dict[str, Resource] = {}
    for entry in raw["resources"]:
        resource = Resource(
            id=entry["id"],
            title=entry["title"],
            type=entry["type"],
            url=entry["url"],
            duration_hours=float(entry["duration_hours"]),
            skill_tags=tuple(entry["skill_tags"]),
            difficulty=entry["difficulty"],
            reason=entry["reason"],
        )
        resources[resource.id] = resource
    return resources


@lru_cache
def load_samples() -> list[dict]:
    raw = _load_json(DATA_DIR / "samples.json")
    return list(raw["samples"])


def adjacent_skill_ids(skill_id: str) -> list[str]:
    """Return adjacent skill ids that exist in the taxonomy."""
    skills = load_skills()
    if skill_id not in skills:
        return []
    return [aid for aid in skills[skill_id].adjacent if _resolve_alias(aid) in skills]


def _resolve_alias(token: str) -> str:
    """Best-effort: map an alias mentioned in adjacency lists to a canonical id."""
    skills = load_skills()
    token_lower = token.lower()
    if token_lower in skills:
        return token_lower
    for skill in skills.values():
        if token_lower == skill.name.lower() or token_lower in (a.lower() for a in skill.aliases):
            return skill.id
    return token_lower
