"""Point the reports DB at a throwaway file so tests never touch the real database."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def _temp_db():
    tmp = Path(tempfile.gettempdir()) / "authentic_test.db"
    if tmp.exists():
        tmp.unlink()
    os.environ["DATABASE_URL"] = f"sqlite:///{tmp.as_posix()}"

    # Force MOCK mode for tests: never hit a real LLM API, even if .env has a key.
    os.environ["GROQ_API_KEY"] = ""
    os.environ["ANTHROPIC_API_KEY"] = ""

    # Settings is lru_cached — clear it so the new env takes effect.
    from app.config import get_settings

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
    try:
        if tmp.exists():
            tmp.unlink()
    except OSError:
        pass  # Windows may still hold the handle briefly; the temp file is harmless.
