"""LLM abstraction layer.

Three providers are wired in:

- ``openai`` — uses the OpenAI Chat Completions API.
- ``groq`` — uses the Groq Chat Completions API (OpenAI-compatible).
- ``mock`` — a fully deterministic local generator that produces
  realistic-looking output for the demo without any network calls.

The rest of the codebase only ever calls ``LLMClient.generate_json`` /
``generate_text`` and never imports a provider directly, so swapping
providers is a single env-var change.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from typing import Any

import httpx

from ..config import Settings, get_settings

log = logging.getLogger(__name__)

_OPENAI_URL = "https://api.openai.com/v1/chat/completions"
_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str | None = None


class LLMClient:
    """Thin wrapper over the configured provider."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    @property
    def provider(self) -> str:
        return self.settings.effective_provider

    @property
    def model(self) -> str | None:
        if self.provider == "openai":
            return self.settings.openai_model
        if self.provider == "groq":
            return self.settings.groq_model
        return "mock-deterministic"

    def generate_text(
        self,
        system: str,
        user: str,
        *,
        temperature: float = 0.3,
        max_tokens: int = 800,
    ) -> LLMResult:
        provider = self.provider
        if provider == "openai":
            return self._call_openai(system, user, temperature=temperature, max_tokens=max_tokens)
        if provider == "groq":
            return self._call_groq(system, user, temperature=temperature, max_tokens=max_tokens)
        return self._mock(system, user)

    def generate_json(
        self,
        system: str,
        user: str,
        *,
        fallback: dict[str, Any],
        temperature: float = 0.2,
        max_tokens: int = 800,
    ) -> dict[str, Any]:
        """Return a JSON dict, gracefully falling back if parsing fails."""
        try:
            result = self.generate_text(
                system + "\n\nReply with strict JSON only — no prose, no markdown.",
                user,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as exc:  # network errors, auth errors, etc.
            log.warning("LLM call failed (%s); using fallback. %s", self.provider, exc)
            return fallback

        text = result.text.strip()
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            log.warning("LLM did not return JSON; using fallback. Raw: %s", text[:200])
        return fallback

    # ------------------------------------------------------------------
    # Provider implementations
    # ------------------------------------------------------------------

    def _call_openai(self, system: str, user: str, *, temperature: float, max_tokens: int) -> LLMResult:
        payload = {
            "model": self.settings.openai_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                _OPENAI_URL,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.settings.openai_api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()
        text = data["choices"][0]["message"]["content"] or ""
        return LLMResult(text=text, provider="openai", model=self.settings.openai_model)

    def _call_groq(self, system: str, user: str, *, temperature: float, max_tokens: int) -> LLMResult:
        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                _GROQ_URL,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.settings.groq_api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()
        text = data["choices"][0]["message"]["content"] or ""
        return LLMResult(text=text, provider="groq", model=self.settings.groq_model)

    def _mock(self, system: str, user: str) -> LLMResult:
        # The mock provider is intentionally not used to generate JSON
        # for the deterministic flows — those flows pass an explicit
        # ``fallback`` dict to ``generate_json`` which gets returned
        # whenever this provider is active.
        digest = abs(hash((system, user))) % 1000
        text = f"[mock-llm:{digest}] " + user.split("\n", 1)[0][:240]
        return LLMResult(text=text, provider="mock", model="mock-deterministic")


_client_singleton: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _client_singleton
    if _client_singleton is None:
        _client_singleton = LLMClient()
    return _client_singleton


def reset_llm_client() -> None:
    """Reset the singleton (used in tests)."""
    global _client_singleton
    _client_singleton = None
