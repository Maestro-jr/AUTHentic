"""Tests that run without an API key (mock mode)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.autopsy import Autopsy
from app.services.indicators import extract_indicators

client = TestClient(app)

SAMPLE = (
    "Dear customer, your MTN account will be blocked in 2 hours. "
    "Verify now at http://mtn-verify.net/login or call +237 650 123 456. Fee 500 FCFA."
)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_autopsy_returns_valid_schema():
    r = client.post("/api/v1/autopsy", json={"content": SAMPLE, "content_type": "text"})
    assert r.status_code == 200
    autopsy = Autopsy.model_validate(r.json())  # raises if the shape is wrong
    assert autopsy.verdict in ("SAFE", "SUSPICIOUS", "DANGER")
    assert 0 <= autopsy.confidence <= 100
    assert autopsy.cause_of_death
    assert autopsy.meta.mock is True


def test_autopsy_rejects_empty_content():
    r = client.post("/api/v1/autopsy", json={"content": "", "content_type": "text"})
    assert r.status_code == 422


def test_indicator_extraction():
    inds = extract_indicators(SAMPLE)
    types = {i.type for i in inds}
    values = " ".join(i.value for i in inds).lower()
    assert "domain" in types or "url" in types
    assert "mtn-verify.net" in values
    assert "phone" in types
    assert "amount" in types


def test_indicators_surface_in_autopsy():
    r = client.post("/api/v1/autopsy", json={"content": SAMPLE})
    body = " ".join(i["value"].lower() for i in r.json()["indicators"])
    assert "mtn-verify.net" in body


def test_health_reports_capabilities():
    caps = client.get("/health").json()["capabilities"]
    assert caps["text"] is True and caps["image"] is True
    assert "audio" in caps  # bool depending on faster-whisper presence


def test_image_autopsy_works_in_mock_mode():
    # A tiny fake base64 'image' — mock mode must not try to read it, just return a verdict.
    r = client.post(
        "/api/v1/autopsy",
        json={"content": "data:image/png;base64,iVBORw0KGgo=", "content_type": "image"},
    )
    assert r.status_code == 200
    assert r.json()["verdict"] in ("SAFE", "SUSPICIOUS", "DANGER")
