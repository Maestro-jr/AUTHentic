"""The local-context brain.

Selects the locally-relevant scam patterns to inject into the autopsy prompt, so the
dissection reflects how the scam really plays out *here* (right brand, right money rail,
right "call this real number" advice).

M1 implementation: keyword + indicator matching over a compact in-code taxonomy that
mirrors docs/LOCAL_CONTEXT.md. Later: load docs/LOCAL_CONTEXT.md directly and/or use
embeddings retrieval.
"""

from __future__ import annotations

from app.schemas.autopsy import Indicator

# (label, trigger keywords, snippet injected into the prompt)
_PATTERNS: list[tuple[str, tuple[str, ...], str]] = [
    (
        "momo_suspension",
        ("mtn", "orange", "momo", "mobile money", "orange money", "account", "block", "suspend", "verify", "*126#"),
        "Mobile Money suspension/verification phishing: fake 'your account will be blocked, "
        "verify here' alerts harvesting PIN/number via cloned login pages. Real agents NEVER ask "
        "for your PIN or OTP. Genuine MTN self-service is *126#, Orange is #150#.",
    ),
    (
        "wrong_transfer",
        ("sent", "mistake", "by mistake", "wrong", "reverse", "send it back", "refund"),
        "Wrong-transfer reversal scam: claims they sent you money by mistake (the SMS confirmation "
        "is faked) and asks you to send it back — there was no real transfer.",
    ),
    (
        "prize",
        ("won", "winner", "congratulations", "lottery", "prize", "draw", "claim", "anniversary"),
        "Prize/lottery scam: you 'won' a draw you never entered; you must pay an activation/delivery "
        "fee to claim. Any prize that requires you to pay first is a scam.",
    ),
    (
        "job_scholarship",
        ("job", "vacancy", "recruitment", "scholarship", "grant", "visa", "registration fee", "ngo", "relief"),
        "Job/scholarship/NGO scam: a selection or offer requiring an up-front fee (registration, "
        "visa, medical, processing). Legitimate employers and scholarships never charge you to be hired/selected.",
    ),
    (
        "emergency",
        ("accident", "hospital", "urgent", "emergency", "arrested", "stranded", "help me", "pastor"),
        "Emergency-impersonation scam: manufactured panic ('your relative had an accident, send money "
        "now') or a hijacked WhatsApp/contact asking for an urgent loan or a 'verification code'.",
    ),
    (
        "investment",
        ("invest", "forex", "crypto", "bitcoin", "returns", "profit", "double", "trading"),
        "Investment scam: guaranteed/high returns, warm patient recruiter, then needs a deposit. "
        "Guaranteed returns do not exist.",
    ),
    (
        "delivery_utility",
        ("parcel", "customs", "clearance", "delivery", "eneo", "camwater", "bill", "disconnect"),
        "Delivery/utility scam: a held parcel needing a clearance fee, or a fake ENEO/Camwater bill / "
        "disconnection threat with a pay-now link.",
    ),
]

_GENERAL = (
    "Context: scams here arrive over SMS, WhatsApp, Facebook, email, calls and voice notes, in "
    "French, English and Pidgin (sometimes mixed). Cameroon numbers are +237 then 9 digits. "
    "Watch for lookalike domains that are almost an official brand domain but not it."
)


def select_context(text: str, indicators: list[Indicator]) -> str:
    """Return prompt-ready local context relevant to this input."""
    haystack = text.lower()
    snippets: list[str] = []
    for _label, keywords, snippet in _PATTERNS:
        if any(k in haystack for k in keywords):
            snippets.append(snippet)

    if any(i.type in ("url", "domain") for i in indicators):
        snippets.append(
            "A link/domain is present — assess whether it is an official brand domain or a lookalike."
        )

    if not snippets:
        return _GENERAL
    return _GENERAL + "\n\nRelevant local patterns:\n- " + "\n- ".join(snippets)
