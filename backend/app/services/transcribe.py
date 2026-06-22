"""Pluggable speech-to-text for scam voice notes / call recordings.

Audio dissection matters for a voice-note-heavy, mobile-first market. Transcription is the
one piece Claude's messages API can't do directly, so we keep it pluggable:

- If `faster-whisper` is installed, we use it locally (no cloud, private).
- Otherwise we fail gracefully with guidance, rather than crashing the whole app.

Install the optional engine with:  pip install faster-whisper
"""

from __future__ import annotations

import base64
import tempfile
from functools import lru_cache
from pathlib import Path


class TranscriptionUnavailable(RuntimeError):
    """Raised when no transcription backend is installed."""


@lru_cache
def _whisper_model():
    from faster_whisper import WhisperModel  # type: ignore

    # "base" is a good speed/quality trade-off for short scam clips on CPU.
    return WhisperModel("base", device="cpu", compute_type="int8")


def is_available() -> bool:
    try:
        import faster_whisper  # type: ignore  # noqa: F401

        return True
    except Exception:  # noqa: BLE001
        return False


def transcribe_base64(audio_b64: str) -> str:
    """Decode a base64 audio payload and return its transcript."""
    if not is_available():
        raise TranscriptionUnavailable(
            "Audio transcription needs the optional 'faster-whisper' package "
            "(pip install faster-whisper). Paste the text instead, or install it."
        )

    raw = base64.b64decode(_strip_data_url(audio_b64))
    with tempfile.NamedTemporaryFile(suffix=".audio", delete=False) as fh:
        fh.write(raw)
        tmp = Path(fh.name)
    try:
        segments, _info = _whisper_model().transcribe(str(tmp), beam_size=1)
        return " ".join(seg.text.strip() for seg in segments).strip()
    finally:
        tmp.unlink(missing_ok=True)


def _strip_data_url(b64: str) -> str:
    """Accept either raw base64 or a 'data:audio/...;base64,XXXX' data URL."""
    if "," in b64 and b64.strip().lower().startswith("data:"):
        return b64.split(",", 1)[1]
    return b64
