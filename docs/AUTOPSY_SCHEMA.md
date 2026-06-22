# The Autopsy Schema

This is the **contract** every client renders and the backend guarantees. The Pydantic model in
`backend/app/schemas/autopsy.py` is the source of truth; `shared/schema/autopsy.schema.json`
mirrors it for the TypeScript clients.

## Request

```jsonc
POST /api/v1/autopsy
{
  "content": "Dear customer, your MTN account will be blocked in 2 hours...",
  "content_type": "text",          // text | url | image | audio
  "language": "auto",              // auto | en | fr | pidgin  (output language)
  "simple_mode": false             // "explain it to my mother" — simplest possible language
}
```

For `image` / `audio`, `content` is a base64 payload (or an uploaded file via multipart); the
backend OCR/ASR-extracts text before dissection.

## Response — `Autopsy`

```jsonc
{
  "verdict": "DANGER",             // SAFE | SUSPICIOUS | DANGER
  "confidence": 92,                // 0–100, calibrated — never fake certainty
  "confidence_note": "The fake mtn-verify.net domain and the 2-hour deadline are the tells.",

  "cause_of_death": "A phishing attack disguised as an MTN account-suspension alert.",
  "murder_weapon": "A lookalike link (mtn-verify.net) leading to a cloned MTN login page.",
  "motive": "To capture your MTN/MoMo login and PIN, then drain your Mobile Money wallet.",

  "psychological_tricks": [
    { "name": "Urgency",   "explanation": "The 2-hour deadline is designed to stop you thinking." },
    { "name": "Authority", "explanation": "It impersonates MTN to borrow trust you give the brand." },
    { "name": "Fear",      "explanation": "Threatening to block your account triggers panic action." }
  ],

  "time_of_death": [               // what would have happened if you complied
    "You click the link and reach a page that looks exactly like MTN.",
    "You enter your number and PIN to 'verify'.",
    "They use it to drain your Mobile Money wallet within minutes.",
    "They then message your contacts from your number to scam them too."
  ],

  "scammers_script": [             // THE killer feature — the attacker's playbook
    "Scare you with a fake account-suspension alert.",
    "Rush you with a countdown so you don't verify.",
    "Send you to a cloned login page.",
    "Harvest your number and PIN.",
    "Drain the wallet, then reuse your account against your friends."
  ],

  "antidote": [                    // exactly what to do now
    { "action": "Do not click the link.", "urgency": "now" },
    { "action": "Delete and block the sender.", "urgency": "now" },
    { "action": "If you entered anything, change your PIN immediately by dialing *126#.", "urgency": "if_exposed" },
    { "action": "Report this number in AUTHentic to protect others.", "urgency": "soon" }
  ],

  "indicators": [                  // extracted + reverse-lookup enriched
    { "type": "url",   "value": "mtn-verify.net", "note": "Not an official MTN domain.", "reported_count": 12 },
    { "type": "phone", "value": "+237 6XX XXX XXX", "note": "Sender number.", "reported_count": 3 }
  ],

  "explain_simple": "Somebody is pretending to be MTN to scare you into giving them your PIN. It is not real. Do not click. Delete it.",

  "teach_back": {                  // optional inoculation prompt
    "question": "Next time a message gives you a short deadline, what should that tell you?",
    "answer": "That someone wants you to act before you think — slow down and verify."
  },

  "share_card": {                  // data for the exportable image card
    "headline": "DANGER — Fake MTN alert",
    "one_liner": "A countdown + a fake link = they want your MoMo PIN.",
    "top_tricks": ["Urgency", "Authority", "Fear"]
  },

  "meta": {
    "model": "claude-sonnet-4-6",
    "language": "en",
    "latency_ms": 2400,
    "schema_version": "1.0"
  }
}
```

## Field rules

- **`verdict`** maps to UI colour: `SAFE` = green, `SUSPICIOUS` = amber, `DANGER` = red.
- **`confidence`** is required and honest. If `< 70`, the UI shows the calibration note prominently
  and softens the verdict language.
- **`psychological_tricks[].name`** should come from a known set where possible (Urgency,
  Authority, Fear, Scarcity, Reciprocity, Social Proof, Greed, Curiosity, Familiarity) so we can
  aggregate which tricks trend.
- **`antidote[].urgency`** ∈ `now | if_exposed | soon`.
- **`indicators[].type`** ∈ `url | domain | phone | email | account_name | amount`.
- **`reported_count`** is filled by the backend reverse-lookup, not the LLM.
- Everything except `verdict`, `confidence`, and `cause_of_death` may be empty for a clearly
  `SAFE` item — a safe message gets a short, reassuring autopsy, not a fabricated threat.

## Versioning
`meta.schema_version` is bumped on any breaking change. Clients should tolerate unknown fields.
