"""Resume / JD lightweight parser.

We split each document into bullet-style chunks so we can attach
meaningful evidence snippets to skill mentions and feed reasonable
strings into the embedding service for similarity matching.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


_BULLET_SPLIT = re.compile(r"(?:\n+|(?<=[.!?])\s+(?=[A-Z]))")


def split_into_chunks(text: str, max_len: int = 280) -> list[str]:
    """Return cleanish bullet-sized chunks for embedding."""
    if not text:
        return []
    raw = [c.strip(" -•\t") for c in _BULLET_SPLIT.split(text)]
    chunks: list[str] = []
    for chunk in raw:
        chunk = re.sub(r"\s+", " ", chunk).strip()
        if not chunk or len(chunk) < 8:
            continue
        if len(chunk) <= max_len:
            chunks.append(chunk)
            continue
        # Long paragraph — split by sentence.
        for sentence in re.split(r"(?<=[.!?])\s+", chunk):
            sentence = sentence.strip()
            if sentence:
                chunks.append(sentence[:max_len])
    return chunks


@dataclass
class ParsedDocument:
    text: str
    chunks: list[str]


def parse_document(text: str) -> ParsedDocument:
    return ParsedDocument(text=text or "", chunks=split_into_chunks(text or ""))


# ---------------------------------------------------------------------------
# JD requirement parsing — used by the scorer to weight skills.
# ---------------------------------------------------------------------------

_REQUIRED_RE = re.compile(
    r"\b(must have|requirements?|required|you have|you'?ll need|you will have)\b",
    re.IGNORECASE,
)
_PREFERRED_RE = re.compile(
    r"\b(nice to have|bonus|preferred|plus|good to have)\b",
    re.IGNORECASE,
)


def jd_section_for(text: str, position: int) -> str:
    """Heuristically classify a JD position into requirement bucket.

    Returns one of: ``"core"``, ``"required"``, ``"preferred"``,
    ``"nice_to_have"``.
    """
    if not text:
        return "preferred"
    # Look at the closest preceding header.
    upto = text[:position].lower()
    last_required = max(
        (m.end() for m in _REQUIRED_RE.finditer(upto)),
        default=-1,
    )
    last_preferred = max(
        (m.end() for m in _PREFERRED_RE.finditer(upto)),
        default=-1,
    )
    if last_required > last_preferred and last_required >= 0:
        return "required"
    if last_preferred > last_required and last_preferred >= 0:
        return "nice_to_have"
    # Default: if the JD is short, assume the skill is core.
    return "preferred"
