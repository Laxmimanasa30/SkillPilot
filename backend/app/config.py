"""Runtime configuration loaded from environment variables.

The app is designed to *always* boot, even with no API keys configured.
When no LLM credentials are present the app degrades to ``mock`` mode
which produces realistic deterministic output for demos.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"

LLMProvider = Literal["openai", "groq", "mock"]


class Settings(BaseSettings):
    """Server + provider configuration."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: LLMProvider = Field(default="mock", alias="LLM_PROVIDER")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")

    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.1-70b-versatile", alias="GROQ_MODEL")

    host: str = Field(default="0.0.0.0", alias="SKILLPILOT_HOST")
    port: int = Field(default=8000, alias="SKILLPILOT_PORT")
    cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="SKILLPILOT_CORS_ORIGINS",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def effective_provider(self) -> LLMProvider:
        """Return the provider we can actually use given the keys present."""
        if self.llm_provider == "openai" and self.openai_api_key:
            return "openai"
        if self.llm_provider == "groq" and self.groq_api_key:
            return "groq"
        return "mock"

    @property
    def is_demo_mode(self) -> bool:
        return self.effective_provider == "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()
