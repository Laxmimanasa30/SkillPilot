"""Tests for skill normalization."""
from __future__ import annotations

from app.services.normalizer import (
    detect_depth_signals,
    detect_recency,
    normalize_text,
)


def test_normalizes_python_and_aliases() -> None:
    text = "I write Python 3 every day. Some Py scripts and CPython internals too."
    doc = normalize_text(text)
    assert "python" in doc.skill_ids


def test_normalizes_react_variants() -> None:
    text = "Built a React.js app with Next.js (App Router) and Tailwind CSS."
    doc = normalize_text(text)
    assert {"react", "nextjs", "tailwind"}.issubset(doc.skill_ids)


def test_does_not_match_substrings() -> None:
    text = "Python is great but I once tried jython and pythonic but not python3-extended."
    doc = normalize_text(text)
    # 'jython' contains 'python' as a substring — must not match.
    matched = [m for m in doc.mentions if m.skill_id == "python"]
    assert all(m.matched_term.lower().startswith("python") for m in matched)


def test_detects_depth_signals() -> None:
    text = (
        "I rely on asyncio and decorators heavily, and ship with pytest. "
        "Sometimes a custom metaclass when I really need to."
    )
    signals = detect_depth_signals(text, "python")
    assert "asyncio" in signals
    assert "decorators" in signals
    assert "metaclass" in signals


def test_recency_detection() -> None:
    text = "Senior Python Engineer 2023 - present at Acme."
    assert detect_recency(text, "python") is True

    older = "Used Python at OldCo from 2014 to 2016."
    assert detect_recency(older, "python") is False


def test_evidence_snippets_have_context() -> None:
    text = (
        "At Acme I built FastAPI services and deployed them to AWS. "
        "Wrote pytest suites and scripted releases."
    )
    doc = normalize_text(text)
    fastapi_evidence = doc.evidence_for("fastapi")
    assert fastapi_evidence
    assert "FastAPI" in fastapi_evidence[0].snippet or "fastapi" in fastapi_evidence[0].snippet.lower()
