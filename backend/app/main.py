"""AUTHentic backend — FastAPI app entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.config import get_settings
from app.routes import autopsy, reports
from app.services import store

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.init_db()
    yield


app = FastAPI(
    title="AUTHentic — Scam Autopsy Engine",
    description="Forensic dissection of scam messages. Paste a scam, get an autopsy.",
    version=__version__,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(autopsy.router)
app.include_router(reports.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    from app.services import transcribe

    provider = settings.provider
    model = (
        settings.groq_model
        if provider == "groq"
        else settings.autopsy_model
        if provider == "anthropic"
        else "mock"
    )
    return {
        "status": "ok",
        "version": __version__,
        "mode": "mock" if settings.mock_mode else "live",
        "provider": provider,
        "model": model,
        "capabilities": {
            "text": True,
            "image": True,
            "audio": transcribe.is_available(),  # needs optional faster-whisper
        },
    }


# Serve the built web app from the backend (one origin → no proxy / CORS / host-check headaches).
# Mounted LAST so /api/* and /health take precedence. Built via `cd webapp && npm run build`.
_DIST = Path(__file__).resolve().parent.parent.parent / "webapp" / "dist"
if _DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_DIST), html=True), name="webapp")
