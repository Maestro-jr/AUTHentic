"""Crowdsourced intelligence: report scams, reverse-lookup, and trends ("Scam of the Week")."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.schemas.autopsy import Indicator, Verdict
from app.services import store
from app.services.indicators import extract_indicators

router = APIRouter(prefix="/api/v1", tags=["intel"])


class ReportRequest(BaseModel):
    # Either pass explicit indicators, or raw content we extract them from.
    content: str | None = Field(None, description="Raw scam text to extract indicators from.")
    indicators: list[Indicator] = Field(default_factory=list)
    verdict: Verdict | None = None
    category: str | None = Field(None, description="Optional scam category label.")


class ReportResponse(BaseModel):
    recorded: int
    message: str


@router.post("/report", response_model=ReportResponse)
def report(req: ReportRequest) -> ReportResponse:
    """Record a scam's indicators so the next person who sees them is warned."""
    indicators = list(req.indicators)
    if req.content:
        indicators += extract_indicators(req.content)
    n = store.add_report(indicators, verdict=req.verdict.value if req.verdict else None, category=req.category)
    return ReportResponse(
        recorded=n,
        message=(
            f"Thank you — {n} indicator(s) recorded. You just helped protect the next person."
            if n
            else "No reportable indicators (links / numbers / emails) found."
        ),
    )


class LookupResponse(BaseModel):
    value: str
    type: str
    reported_count: int


@router.get("/lookup", response_model=LookupResponse)
def lookup(value: str, type: str = "phone") -> LookupResponse:
    """Has this number / link / email been reported before?"""
    ind = Indicator(type=type, value=value)  # type: ignore[arg-type]
    counts = store.lookup_counts([ind])
    return LookupResponse(value=value, type=type, reported_count=counts.get((type, value), 0))


@router.get("/trends")
def trends(days: int = 7, limit: int = 10) -> dict:
    """The most-reported indicators recently — feeds 'Scam of the Week'."""
    return {"window_days": days, "items": store.trends(days=days, limit=limit)}
