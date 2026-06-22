"""Pull concrete indicators (links, phones, domains, emails, money) out of raw text.

Deterministic and fast — runs on OCR'd / transcribed text too. These feed both the
autopsy prompt (so the LLM reasons about real artifacts) and the reverse-lookup (M4).
"""

from __future__ import annotations

import re

from app.schemas.autopsy import Indicator

# Order matters: extract URLs/emails before bare domains/phones to avoid double-counting.
_URL_RE = re.compile(r"\b((?:https?://)?[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9-]+)+(?:/[^\s]*)?)", re.I)
_EMAIL_RE = re.compile(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", re.I)
# Cameroon-friendly: +237 then 9 digits, or a bare 9-digit local number starting 6.
_PHONE_RE = re.compile(r"(?:\+?237[\s.-]?)?(?:6\d{2}[\s.-]?\d{3}[\s.-]?\d{3}|\d{9,})")
_AMOUNT_RE = re.compile(r"\b\d[\d\s.,]*\s?(?:fcfa|xaf|cfa|frs?|\$|€|usd|eur)\b", re.I)

_COMMON_TLDS = (".com", ".net", ".org", ".cm", ".info", ".biz", ".xyz", ".top", ".online", ".site")


def _domain_of(url: str) -> str:
    host = re.sub(r"^https?://", "", url, flags=re.I).split("/")[0]
    return host.lower()


def extract_indicators(text: str) -> list[Indicator]:
    found: dict[tuple[str, str], Indicator] = {}

    def add(itype: str, value: str, note: str = "") -> None:
        value = value.strip().rstrip(".,);:")
        if not value:
            return
        key = (itype, value.lower())
        if key not in found:
            found[key] = Indicator(type=itype, value=value, note=note)

    for m in _EMAIL_RE.finditer(text):
        add("email", m.group(0))

    emails = {i.value.lower() for i in found.values() if i.type == "email"}
    for m in _URL_RE.finditer(text):
        raw = m.group(1)
        if "@" in raw or raw.lower() in emails:
            continue
        if not any(t in raw.lower() for t in _COMMON_TLDS) and "://" not in raw.lower():
            continue
        domain = _domain_of(raw)
        if "/" in raw or raw.lower().startswith(("http://", "https://")):
            add("url", raw)
        add("domain", domain)

    for m in _PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if len(digits) >= 9:
            add("phone", m.group(0).strip())

    for m in _AMOUNT_RE.finditer(text):
        add("amount", m.group(0))

    return list(found.values())
