"""The Autopsy schema — the single source of truth for the engine's output.

Mirror any change here into `shared/schema/autopsy.schema.json` for the TS clients.
See docs/AUTOPSY_SCHEMA.md for the human-readable spec.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0"


class Verdict(str, Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    DANGER = "DANGER"


ContentType = Literal["text", "url", "image", "audio"]
Language = Literal["auto", "en", "fr", "pidgin"]
IndicatorType = Literal["url", "domain", "phone", "email", "account_name", "amount"]
Urgency = Literal["now", "if_exposed", "soon"]


# ---- Request ---------------------------------------------------------------


class AutopsyRequest(BaseModel):
    content: str = Field(..., min_length=1, description="The suspicious item, or base64 for image/audio.")
    content_type: ContentType = "text"
    language: Language = "auto"
    simple_mode: bool = Field(False, description="'Explain it to my mother' — simplest possible language.")


# ---- Response pieces -------------------------------------------------------


class PsychologicalTrick(BaseModel):
    name: str = Field(..., description="e.g. Urgency, Authority, Fear, Scarcity, Greed.")
    explanation: str


class AntidoteStep(BaseModel):
    action: str
    urgency: Urgency = "soon"


class Indicator(BaseModel):
    type: IndicatorType
    value: str
    note: str = ""
    reported_count: int = Field(0, description="Filled by reverse-lookup, not the LLM.")


class TeachBack(BaseModel):
    question: str
    answer: str


class ShareCard(BaseModel):
    headline: str
    one_liner: str
    top_tricks: list[str] = Field(default_factory=list)


class AutopsyMeta(BaseModel):
    model: str
    language: str = "en"
    latency_ms: int = 0
    schema_version: str = SCHEMA_VERSION
    mock: bool = False


# ---- Response --------------------------------------------------------------


class Autopsy(BaseModel):
    verdict: Verdict
    confidence: int = Field(..., ge=0, le=100, description="Calibrated — never fake certainty.")
    confidence_note: str = ""

    cause_of_death: str = Field(..., description="The attack type, in plain language.")
    murder_weapon: str = ""
    motive: str = ""

    psychological_tricks: list[PsychologicalTrick] = Field(default_factory=list)
    time_of_death: list[str] = Field(default_factory=list)
    scammers_script: list[str] = Field(default_factory=list)
    antidote: list[AntidoteStep] = Field(default_factory=list)
    indicators: list[Indicator] = Field(default_factory=list)

    explain_simple: str = ""
    teach_back: TeachBack | None = None
    share_card: ShareCard | None = None

    meta: AutopsyMeta
