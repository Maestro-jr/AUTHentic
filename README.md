# AUTHentic — The Scam Autopsy Engine

> You bring it a scam that almost got you. It tells you exactly how it works, why it
> nearly worked, and makes you permanently harder to fool — in your language, in three seconds.

Most security tools answer *"is this dangerous, yes or no."* **AUTHentic answers *why*** — it
performs a forensic dissection of a suspicious message and turns every near-miss into a lesson.
It is not a filter. It is a teacher that happens to also protect you.

---

## What it does

Paste anything suspicious — an email, SMS, WhatsApp message, screenshot, link, job offer,
"you've won" message — and AUTHentic returns a structured **autopsy**:

| Section | What it tells you |
|---|---|
| **Verdict** | `SAFE` / `SUSPICIOUS` / `DANGER` + a calibrated confidence level, in 3 seconds |
| **Cause of death** | The attack type, in plain language |
| **The murder weapon** | The specific technical mechanism (fake link, spoofed sender, cloned page) |
| **The motive** | What they actually want (your PIN, password, a deposit fee, remote access) |
| **The psychological trick** | The exact manipulation principle used (urgency, authority, fear) |
| **Time of death** | What would have happened, step by step, if you had complied |
| **The Scammer's Script** | The whole trap from the attacker's point of view |
| **The antidote** | Exactly what to do now |

See the full product vision in [`docs/VISION.md`](docs/VISION.md).

## Why this is different

- **It teaches.** Every scam a user survives makes them permanently harder to scam.
- **Local-context brain.** Tuned for the scams that actually circulate locally (MTN / Orange
  Money impersonations, fake NGO & scholarship offers, "your relative had an accident" calls,
  bilingual FR/EN patterns) — not a generic global filter.
- **Voice & image native.** Forward a screenshot or a scam voice note; it reads/transcribes and dissects.
- **Crowdsourced intelligence.** Reverse-lookup of numbers/links/names builds a living scam
  database — the 10,000th victim is protected by the first reporter.
- **Viral by design.** Shareable autopsy cards and a "Scammer's Script" people send to family.

## Surfaces

AUTHentic ships as multiple clients over one shared engine:

- **Web app** — the paste-box tool (text, screenshots, and voice notes).
- **Browser extension** — popup + right-click "Autopsy this" + on-page ⚠️ link-mismatch badges.
- **Telegram bot** — forward a scam (text / image / voice note), get an autopsy back.
- **WhatsApp bot** — planned; the renderer is already channel-agnostic.

## Architecture at a glance

```
AUTHentic/
├── backend/      FastAPI engine — the autopsy brain (LLM + local-context + crowdsource DB)
├── webapp/       React + TypeScript + Vite — the paste-box web tool
├── extension/    WXT + React — browser extension (shares UI + types with webapp)
├── shared/       Shared types / JSON schema — single source of truth for the autopsy shape
└── docs/         All design docs (markdown)
```

Full detail: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · Roadmap: [`docs/ROADMAP.md`](docs/ROADMAP.md)

## Quick start

**Whole stack with Docker** (simplest):
```bash
ANTHROPIC_API_KEY=sk-ant-... docker compose up --build
# web app → http://localhost:8080 · backend → http://localhost:8000/docs
```

**Or run pieces locally:**
```bash
# Backend (the engine) — runs in mock mode with no API key
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
cp .env.example .env          # then add your ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8200   # http://127.0.0.1:8200/docs

# Web app (new terminal)
cd webapp && npm install && npm run dev      # http://localhost:5173

# Extension (new terminal)
cd extension && npm install && npm run dev   # loads into a browser

# Telegram bot (optional)
cd backend && TELEGRAM_BOT_TOKEN=... python -m app.bots.telegram
```

> Local backend uses port **8200** (port 8000 is often taken on Windows). Full setup and
> deployment: [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md) · [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Documentation

| Doc | Purpose |
|---|---|
| [VISION.md](docs/VISION.md) | The full product vision and the "why this is a company" |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, components, data flow |
| [AUTOPSY_SCHEMA.md](docs/AUTOPSY_SCHEMA.md) | The structured autopsy output contract |
| [LOCAL_CONTEXT.md](docs/LOCAL_CONTEXT.md) | Local scam taxonomy — the "local-context brain" |
| [ROADMAP.md](docs/ROADMAP.md) | Milestones from event-MVP to movement |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | How to run, test, and contribute |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Docker Compose + managed-host deployment |

---

*Everything in this repo is markdown-first by design — fast to read, fast to edit, fast to ship.*
