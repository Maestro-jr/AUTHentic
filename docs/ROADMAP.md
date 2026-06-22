# Roadmap — from event-MVP to movement

Milestones are ordered by leverage. Each one ships something usable.

## M0 — Foundation ✅ (this commit)
Repo, docs, architecture, autopsy schema, local-context taxonomy, backend skeleton.

## M1 — The paste-box that works (event MVP) ✅ (deploy pending)
The single thing the event needs: paste text → 3-second verdict → full autopsy.
- [x] Backend `POST /api/v1/autopsy` returns a schema-valid `Autopsy` (live Claude + mock mode).
- [x] Indicator extraction (urls / phones / domains / amounts) on text input.
- [x] Local-context injection (Cameroonian scam patterns).
- [x] Web app: paste box, colour-coded verdict, full dissection, loading/error states.
- [x] "Explain it to my mother" toggle (simple_mode).
- [x] Deploy config — Docker Compose + Dockerfiles + managed-host guide (`docs/DEPLOYMENT.md`).

## M2 — Shareable + memorable (mostly done)
The growth mechanics.
- [x] Shareable autopsy card export (PNG, dependency-free SVG→canvas).
- [x] The Scammer's Script rendered as a step timeline.
- [x] Teach-back micro-question after an autopsy.
- [x] Survivor Score + streak (local-storage first, no accounts).

## M3 — Image & voice native ✅
Meet the mobile-first, voice-note market.
- [x] Image upload → Claude reads the text natively (no OCR dep) → dissect.
- [x] Audio (scam voice note) → transcribe (optional faster-whisper) → dissect.
- [x] Multilingual output (EN / FR / Pidgin) via `language` + simple_mode.
- [x] Web app + extension upload UI (📎 image / voice note).

## M4 — Crowdsourced intelligence 🎯 IN PROGRESS
The network effect.
- [x] `POST /api/v1/report` + reports DB (SQLite).
- [x] Reverse-lookup of numbers / domains / account names → `reported_count` in autopsies.
- [x] `GET /api/v1/trends` — "Scam of the Week".

## M5 — Browser extension ✅ (core done)
- [x] WXT extension reusing webapp components + shared types (`@webapp/*` alias).
- [x] Right-click "Autopsy this selection"; popup paste box.
- [x] Builds for Chrome (MV3) + Firefox (MV2); typecheck clean.
- [x] Inline link-risk badges on pages (content script: flags displayed-domain ≠ real-domain).
- [ ] Toolbar icons (still uses WXT default).

## M6 — Bots & reach (started)
- [x] Telegram bot: forward text / screenshot / voice note, get an autopsy back (long-polling).
- [ ] WhatsApp bot (Cloud API / Twilio webhook) — renderer is already channel-agnostic.
- [ ] Proactive "Scam of the Week" broadcast opt-in.

## Later / exploration
- Accounts + cross-device Survivor Score and history.
- Confidence model fine-tuning on local data.
- Partnerships: telcos, banks, universities, news outlets (early-warning credibility).
- Postgres + proper analytics for trend detection.

---
**Guiding rule:** every milestone must make a real user, in their real language, harder to scam.
If a feature doesn't teach or protect, it waits.
