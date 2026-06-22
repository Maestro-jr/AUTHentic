"""Bot message formatting (no network / no token needed)."""

from __future__ import annotations

from app.bots.format import autopsy_to_html
from app.schemas.autopsy import AutopsyRequest
from app.services.autopsy_engine import run_autopsy


def test_autopsy_renders_to_telegram_html():
    autopsy = run_autopsy(AutopsyRequest(content="Your MTN account will be blocked, verify now"))
    html = autopsy_to_html(autopsy)
    assert autopsy.verdict.value in html
    assert "Cause of death" in html
    assert "&" not in html or "&amp;" in html or "&lt;" in html  # escaping is applied
    assert len(html) <= 8000
