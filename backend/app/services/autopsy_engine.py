"""The autopsy engine: turn a suspicious message into a structured Autopsy.

Calls Claude with forced tool-use so the model must return schema-valid JSON. Falls back
to a realistic MOCK autopsy when no API key is set, so the frontend can be built offline.
"""

from __future__ import annotations

import re
import time
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.schemas.autopsy import (
    SCHEMA_VERSION,
    Autopsy,
    AutopsyMeta,
    AutopsyRequest,
    Indicator,
)
from app.services.indicators import extract_indicators
from app.services.local_context import select_context
from app.services import store, transcribe

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "autopsy_system.md"


@lru_cache
def _system_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


# JSON schema for the forced tool. Mirrors app/schemas/autopsy.py minus system-filled fields.
_AUTOPSY_TOOL = {
    "name": "record_autopsy",
    "description": "Record the structured forensic autopsy of the analyzed message.",
    "input_schema": {
        "type": "object",
        "properties": {
            "verdict": {"type": "string", "enum": ["SAFE", "SUSPICIOUS", "DANGER"]},
            "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
            "confidence_note": {"type": "string"},
            "cause_of_death": {"type": "string"},
            "murder_weapon": {"type": "string"},
            "motive": {"type": "string"},
            "psychological_tricks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"name": {"type": "string"}, "explanation": {"type": "string"}},
                    "required": ["name", "explanation"],
                },
            },
            "time_of_death": {"type": "array", "items": {"type": "string"}},
            "scammers_script": {"type": "array", "items": {"type": "string"}},
            "antidote": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "urgency": {"type": "string", "enum": ["now", "if_exposed", "soon"]},
                    },
                    "required": ["action"],
                },
            },
            "indicators": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "type": {
                            "type": "string",
                            "enum": ["url", "domain", "phone", "email", "account_name", "amount"],
                        },
                        "value": {"type": "string"},
                        "note": {"type": "string"},
                    },
                    "required": ["type", "value"],
                },
            },
            "explain_simple": {"type": "string"},
            "teach_back": {
                "type": "object",
                "properties": {"question": {"type": "string"}, "answer": {"type": "string"}},
                "required": ["question", "answer"],
            },
            "share_card": {
                "type": "object",
                "properties": {
                    "headline": {"type": "string"},
                    "one_liner": {"type": "string"},
                    "top_tricks": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["headline", "one_liner"],
            },
        },
        "required": ["verdict", "confidence", "cause_of_death"],
    },
}


_LANGUAGE_NAMES = {
    "auto": "the same language as the message",
    "en": "English",
    "fr": "French (Français)",
    "pidgin": "Cameroonian Pidgin English (West African Pidgin) — write the ENTIRE response in Pidgin",
}


def _build_user_message(
    req: AutopsyRequest, analysis_text: str, local_context: str, indicators: list
) -> str:
    lang = _LANGUAGE_NAMES.get(req.language, req.language)
    indicator_lines = (
        "\n".join(f"- {i.type}: {i.value}" for i in indicators) or "- (none detected)"
    )
    if req.content_type == "image":
        item = "MESSAGE TO DISSECT: read the text in the attached image and dissect it."
    else:
        item = f'MESSAGE TO DISSECT (content_type={req.content_type}):\n"""\n{analysis_text}\n"""'
    return (
        f"OUTPUT LANGUAGE: {lang}\n"
        f"SIMPLE MODE (explain it to my mother): {req.simple_mode}\n\n"
        f"LOCAL CONTEXT:\n{local_context}\n\n"
        f"INDICATORS EXTRACTED BY THE SYSTEM:\n{indicator_lines}\n\n"
        f"{item}"
    )


def run_autopsy(req: AutopsyRequest) -> Autopsy:
    settings = get_settings()
    started = time.perf_counter()

    # Resolve the input into analysis text (+ an optional image for Claude's vision).
    # Base64 payloads (image/audio) are only processed in live mode — mock mode skips them.
    image_b64: str | None = None
    analysis_text = req.content if req.content_type in ("text", "url") else ""
    if not settings.mock_mode:
        if req.content_type == "audio":
            analysis_text = transcribe.transcribe_base64(req.content)
        elif req.content_type == "image":
            image_b64 = req.content

    indicators = extract_indicators(analysis_text)
    local_context = select_context(analysis_text, indicators)

    if settings.mock_mode:
        data = _mock_autopsy(req, indicators)
        model_name = "mock"
    elif settings.provider == "groq":
        data = _call_groq(req, analysis_text, image_b64, local_context, indicators, settings)
        model_name = settings.groq_vision_model if image_b64 else settings.groq_model
    else:
        data = _call_claude(req, analysis_text, image_b64, local_context, indicators, settings)
        model_name = settings.autopsy_model

    # LLMs (esp. via JSON mode) sometimes return a field with the wrong type — coerce to the
    # schema so a stray string where a list belongs never crashes the whole autopsy.
    data = _coerce_autopsy(data)

    # Merge system-extracted indicators with any the model surfaced (system value wins on type+value).
    data.setdefault("indicators", [])
    seen = {(i.get("type"), str(i.get("value", "")).lower()) for i in data["indicators"]}
    for ind in indicators:
        if (ind.type, ind.value.lower()) not in seen:
            data["indicators"].append({"type": ind.type, "value": ind.value, "note": ind.note})

    # Reverse-lookup: enrich each indicator with how often it's been reported before.
    try:
        counts = store.lookup_counts(
            [Indicator(type=i["type"], value=i["value"]) for i in data["indicators"] if i.get("value")]
        )
        for i in data["indicators"]:
            i["reported_count"] = counts.get((i.get("type"), i.get("value")), 0)
    except Exception:  # noqa: BLE001 — lookup is best-effort, never block an autopsy
        pass

    data["meta"] = AutopsyMeta(
        model=model_name,
        language="auto" if req.language == "auto" else req.language,
        latency_ms=int((time.perf_counter() - started) * 1000),
        schema_version=SCHEMA_VERSION,
        mock=settings.mock_mode,
    ).model_dump()

    return Autopsy.model_validate(data)


def _call_claude(
    req: AutopsyRequest,
    analysis_text: str,
    image_b64: str | None,
    local_context: str,
    indicators: list,
    settings,
) -> dict:
    import anthropic

    text_block = {"type": "text", "text": _build_user_message(req, analysis_text, local_context, indicators)}
    content: list = [text_block]
    if image_b64:
        media_type, data = _parse_image(image_b64)
        # Image first, then the instruction — matches Anthropic's vision guidance.
        content = [
            {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": data}},
            text_block,
        ]

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    resp = client.messages.create(
        model=settings.autopsy_model,
        max_tokens=2000,
        system=_system_prompt(),
        tools=[_AUTOPSY_TOOL],
        tool_choice={"type": "tool", "name": "record_autopsy"},
        messages=[{"role": "user", "content": content}],
    )
    for block in resp.content:
        if block.type == "tool_use" and block.name == "record_autopsy":
            return dict(block.input)
    raise RuntimeError("Model did not return a record_autopsy tool call.")


_JSON_INSTRUCTION = """
Respond with ONLY a single JSON object (no prose, no markdown fences) with EXACTLY these keys:
{
  "verdict": "SAFE" | "SUSPICIOUS" | "DANGER",
  "confidence": integer 0-100,
  "confidence_note": string,
  "cause_of_death": string,
  "murder_weapon": string,
  "motive": string,
  "psychological_tricks": [{"name": string, "explanation": string}],
  "time_of_death": [string],
  "scammers_script": [string],
  "antidote": [{"action": string, "urgency": "now"|"if_exposed"|"soon"}],
  "indicators": [{"type": "url"|"domain"|"phone"|"email"|"account_name"|"amount", "value": string, "note": string}],
  "explain_simple": string,
  "teach_back": {"question": string, "answer": string},
  "share_card": {"headline": string, "one_liner": string, "top_tricks": [string]}
}
"""


def _as_str(v) -> str:
    if v is None:
        return ""
    if isinstance(v, list):
        return " ".join(str(x) for x in v)
    return str(v)


def _as_list_of_str(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return []
        # Split a numbered/bulleted/newline list; fall back to sentences; else the whole string.
        parts = re.split(r"\n+|(?:^|\s)\d+[.)]\s+", s)
        parts = [p.strip(" -•\t") for p in parts if p and p.strip(" -•\t")]
        if len(parts) <= 1:
            parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", s) if p.strip()]
        return parts or [s]
    return [str(v)]


def _coerce_autopsy(data: dict) -> dict:
    """Make a model's JSON tolerant: fix wrong types so it always matches the Autopsy schema."""
    if not isinstance(data, dict):
        raise RuntimeError("Model did not return a JSON object.")
    out = dict(data)

    for k in ("cause_of_death", "murder_weapon", "motive", "confidence_note", "explain_simple"):
        if k in out:
            out[k] = _as_str(out[k])

    for k in ("time_of_death", "scammers_script"):
        out[k] = _as_list_of_str(out.get(k))

    # psychological_tricks -> [{name, explanation}]
    tricks = out.get("psychological_tricks")
    norm: list = []
    if isinstance(tricks, list):
        for t in tricks:
            if isinstance(t, dict) and t.get("name"):
                norm.append({"name": _as_str(t.get("name")), "explanation": _as_str(t.get("explanation"))})
            elif isinstance(t, str) and t.strip():
                norm.append({"name": t.strip(), "explanation": ""})
    elif isinstance(tricks, dict):
        norm = [{"name": str(n), "explanation": _as_str(e)} for n, e in tricks.items()]
    out["psychological_tricks"] = norm

    # antidote -> [{action, urgency}]
    ant = out.get("antidote")
    norm = []
    items = ant if isinstance(ant, list) else _as_list_of_str(ant)
    for a in items:
        if isinstance(a, dict) and a.get("action"):
            u = a.get("urgency", "soon")
            norm.append({"action": _as_str(a.get("action")), "urgency": u if u in ("now", "if_exposed", "soon") else "soon"})
        elif isinstance(a, str) and a.strip():
            norm.append({"action": a.strip(), "urgency": "soon"})
    out["antidote"] = norm

    # indicators -> [{type, value, note}] (drop malformed; the system re-adds the real ones)
    valid = {"url", "domain", "phone", "email", "account_name", "amount"}
    norm = []
    if isinstance(out.get("indicators"), list):
        for i in out["indicators"]:
            if isinstance(i, dict) and i.get("type") in valid and i.get("value"):
                norm.append({"type": i["type"], "value": _as_str(i["value"]), "note": _as_str(i.get("note", ""))})
    out["indicators"] = norm

    # confidence -> int 0..100
    c = out.get("confidence")
    if isinstance(c, str):
        m = re.search(r"\d+", c)
        c = int(m.group()) if m else 50
    try:
        c = int(c)
    except (TypeError, ValueError):
        c = 50
    out["confidence"] = max(0, min(100, c))

    # verdict
    v = _as_str(out.get("verdict")).upper().strip()
    out["verdict"] = v if v in ("SAFE", "SUSPICIOUS", "DANGER") else "SUSPICIOUS"

    tb = out.get("teach_back")
    out["teach_back"] = (
        {"question": _as_str(tb["question"]), "answer": _as_str(tb["answer"])}
        if isinstance(tb, dict) and tb.get("question") and tb.get("answer")
        else None
    )

    sc = out.get("share_card")
    out["share_card"] = (
        {"headline": _as_str(sc["headline"]), "one_liner": _as_str(sc.get("one_liner", "")), "top_tricks": _as_list_of_str(sc.get("top_tricks"))}
        if isinstance(sc, dict) and sc.get("headline")
        else None
    )

    return out


def _extract_json(text: str) -> dict:
    """Parse a JSON object from a model response, tolerating stray prose or code fences."""
    import json

    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1].lstrip("json").strip() if "```" in text[3:] else text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def _call_groq(
    req: AutopsyRequest,
    analysis_text: str,
    image_b64: str | None,
    local_context: str,
    indicators: list,
    settings,
) -> dict:
    import httpx

    system = _system_prompt() + "\n\n" + _JSON_INSTRUCTION
    user_text = _build_user_message(req, analysis_text, local_context, indicators)

    if image_b64:
        media_type, data = _parse_image(image_b64)
        model = settings.groq_vision_model
        user_content: object = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{data}"}},
        ]
    else:
        model = settings.groq_model
        user_content = user_text

    payload = {
        "model": model,
        "max_tokens": 2000,
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ],
    }
    resp = httpx.post(
        f"{settings.groq_base_url}/chat/completions",
        headers={"Authorization": f"Bearer {settings.groq_api_key}"},
        json=payload,
        timeout=60.0,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    return _extract_json(content)


def _parse_image(b64: str) -> tuple[str, str]:
    """Return (media_type, raw_base64) from a data URL or bare base64 string."""
    if b64.strip().lower().startswith("data:") and "," in b64:
        header, data = b64.split(",", 1)
        media_type = header[5:].split(";")[0] or "image/png"
        return media_type, data
    return "image/png", b64


def _mock_autopsy(req: AutopsyRequest, indicators: list) -> dict:
    """A realistic canned DANGER autopsy so the UI can be built without an API key."""
    return {
        "verdict": "DANGER",
        "confidence": 90,
        "confidence_note": "MOCK MODE — set ANTHROPIC_API_KEY for a real analysis of your input.",
        "cause_of_death": "A phishing attack disguised as a Mobile Money account alert.",
        "murder_weapon": "A lookalike link leading to a cloned login page that captures your PIN.",
        "motive": "To steal your Mobile Money login and PIN, then drain your wallet.",
        "psychological_tricks": [
            {"name": "Urgency", "explanation": "A short deadline is used to stop you thinking."},
            {"name": "Authority", "explanation": "It impersonates a trusted brand to borrow its credibility."},
            {"name": "Fear", "explanation": "Threatening your account triggers panic action."},
        ],
        "time_of_death": [
            "You click the link and reach a page that looks like the real one.",
            "You enter your number and PIN to 'verify'.",
            "They drain your Mobile Money wallet within minutes.",
            "They then message your contacts to scam them too.",
        ],
        "scammers_script": [
            "Scare you with a fake account alert.",
            "Rush you with a countdown.",
            "Send you to a cloned login page.",
            "Harvest your number and PIN.",
            "Drain the wallet, then reuse your account against your friends.",
        ],
        "antidote": [
            {"action": "Do not click any link in the message.", "urgency": "now"},
            {"action": "Delete and block the sender.", "urgency": "now"},
            {"action": "If you entered your PIN, change it immediately (MTN *126#, Orange #150#).", "urgency": "if_exposed"},
            {"action": "Report the number/link in AUTHentic to protect others.", "urgency": "soon"},
        ],
        "explain_simple": (
            "Somebody is pretending to be your network to scare you into giving them your PIN. "
            "It is not real. Do not click anything. Just delete it."
        ),
        "teach_back": {
            "question": "When a message gives you a short deadline, what should that tell you?",
            "answer": "Someone wants you to act before you think — slow down and verify.",
        },
        "share_card": {
            "headline": "DANGER — Fake account alert",
            "one_liner": "A countdown + a fake link = they want your PIN.",
            "top_tricks": ["Urgency", "Authority", "Fear"],
        },
    }
