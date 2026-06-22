"""The autopsy endpoint — the core of the engine."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.autopsy import Autopsy, AutopsyRequest
from app.services.autopsy_engine import run_autopsy
from app.services.transcribe import TranscriptionUnavailable

router = APIRouter(prefix="/api/v1", tags=["autopsy"])


@router.post("/autopsy", response_model=Autopsy)
def autopsy(req: AutopsyRequest) -> Autopsy:
    """Dissect a suspicious message and return a structured forensic autopsy.

    Accepts text, a URL, an image (base64 — Claude reads the text in it), or audio
    (base64 — transcribed first, then dissected).
    """
    try:
        return run_autopsy(req)
    except TranscriptionUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 — surface a clean error to clients
        raise HTTPException(status_code=502, detail=f"Autopsy failed: {exc}") from exc
