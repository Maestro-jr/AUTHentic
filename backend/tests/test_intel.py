"""M4 — crowdsourced intelligence: report, reverse-lookup, trends."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SCAM = "Verify your MTN account at http://mtn-verify.net or call +237 650 123 456"


def test_report_then_lookup_and_enrich():
    # Report the scam — indicators get extracted and stored.
    r = client.post("/api/v1/report", json={"content": SCAM, "verdict": "DANGER"})
    assert r.status_code == 200
    assert r.json()["recorded"] >= 2  # domain + phone (at least)

    # Reverse-lookup the phone in a tolerant format — should match the normalized record.
    r = client.get("/api/v1/lookup", params={"value": "650123456", "type": "phone"})
    assert r.status_code == 200
    assert r.json()["reported_count"] >= 1

    # A fresh autopsy on the same content should now carry reported_count on its indicators.
    r = client.post("/api/v1/autopsy", json={"content": SCAM})
    indicators = r.json()["indicators"]
    assert any(i.get("reported_count", 0) >= 1 for i in indicators)


def test_trends_lists_reported_indicators():
    client.post("/api/v1/report", json={"content": SCAM, "verdict": "DANGER"})
    r = client.get("/api/v1/trends", params={"days": 7})
    assert r.status_code == 200
    items = r.json()["items"]
    assert any("mtn-verify.net" in it["value"] for it in items)


def test_report_with_no_indicators():
    r = client.post("/api/v1/report", json={"content": "hello how are you today"})
    assert r.status_code == 200
    assert r.json()["recorded"] == 0
