"""Runtime configuration, loaded from environment / .env."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    autopsy_model: str = "claude-sonnet-4-6"
    autopsy_model_deep: str = "claude-opus-4-8"

    # Groq (OpenAI-compatible, fast, free-tier friendly). If set, it is preferred over Anthropic.
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_vision_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    database_url: str = "sqlite:///./authentic.db"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # Browser extensions call the API directly from a chrome-extension:// or
    # moz-extension:// origin (no dev proxy), so allow those by regex.
    cors_origin_regex: str = r"^(chrome-extension|moz-extension)://.*$"

    @property
    def provider(self) -> str:
        """Which LLM backend to use: 'groq', 'anthropic', or 'mock' (no key set)."""
        if self.groq_api_key.strip():
            return "groq"
        if self.anthropic_api_key.strip():
            return "anthropic"
        return "mock"

    @property
    def mock_mode(self) -> bool:
        """No API key → return canned autopsies so the frontend can be built offline."""
        return self.provider == "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()
