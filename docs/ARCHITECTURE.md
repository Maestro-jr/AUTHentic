# Architecture

AUTHentic is a **monorepo**: several thin clients over one shared engine. The clients differ
only in how a user hands a suspicious item in and how the autopsy is displayed; the dissection
logic lives in exactly one place — the backend.

```
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Web app    │   │  Extension   │   │  Bots (later)│   ← clients (React / WXT / chat)
│ (paste box)  │   │ (right-click)│   │ (WhatsApp…)  │
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                  │
       └──────────────────┴──────────────────┘
                          │  HTTPS / JSON  (shared autopsy schema)
                 ┌────────▼─────────┐
                 │   FastAPI engine │
                 │  ┌─────────────┐ │
                 │  │ Autopsy svc │ │  LLM (Claude) + structured output
                 │  ├─────────────┤ │
                 │  │ Local-ctx   │ │  Cameroonian scam taxonomy + retrieval
                 │  ├─────────────┤ │
                 │  │ Extractors  │ │  links / numbers / domains from text+OCR+ASR
                 │  ├─────────────┤ │
                 │  │ Lookup +    │ │  crowdsourced reports DB (reverse lookup)
                 │  │ Reports     │ │
                 │  └─────────────┘ │
                 └────────┬─────────┘
                          │
                 ┌────────▼─────────┐
                 │   Data stores    │  SQLite (dev) → Postgres (prod)
                 └──────────────────┘
```

## Components

### `backend/` — the engine (FastAPI, Python 3.12)
The only place that knows how to perform an autopsy.

- **`app/main.py`** — FastAPI app, CORS, router registration, `/health`.
- **`app/config.py`** — settings via env (`ANTHROPIC_API_KEY`, model id, CORS origins).
- **`app/schemas/`** — Pydantic models. The `Autopsy` model is the **source of truth** for the
  output shape; it is mirrored to `shared/schema` for the TS clients.
- **`app/services/autopsy_engine.py`** — builds the prompt, calls the LLM with forced
  structured output, validates against the schema, returns an `Autopsy`.
- **`app/services/indicators.py`** — pulls URLs, phone numbers, domains, money amounts out of
  the raw input (works on OCR'd / transcribed text too).
- **`app/services/local_context.py`** — selects relevant local scam patterns to inject into the
  prompt (the "local-context brain"). Backed by `docs/LOCAL_CONTEXT.md` + `app/data/`.
- **`app/routes/`** — `autopsy`, `lookup`, `reports`, `trends` (Scam of the Week).
- **`app/prompts/`** — the system prompt(s), kept as markdown so they are easy to iterate.

### `webapp/` — the paste-box tool (React + TS + Vite)
First milestone. A single big input, a 3-second colour-coded verdict, then the full autopsy
below. Includes "explain it to my mother" mode and the shareable autopsy card export.

### `extension/` — browser extension (WXT + React + TS)
Reuses the webapp's components and the shared types. Adds a right-click "Autopsy this selection"
and a popup paste box. WXT gives one codebase for Chrome + Firefox.

### `shared/` — the contract
Language-neutral JSON Schema + generated TypeScript types for the autopsy shape, so the webapp
and extension never drift from the backend.

## Data flow (one autopsy)

1. Client sends `{ content, content_type, language?, simple_mode? }` to `POST /api/v1/autopsy`.
2. Backend extracts indicators (links/numbers/domains) and, for image/audio, runs OCR/ASR first.
3. `local_context` selects matching local scam patterns.
4. `autopsy_engine` calls the LLM with the system prompt + input + indicators + local context,
   forcing output that matches the `Autopsy` schema.
5. Extracted indicators are checked against the reports DB (reverse-lookup) and merged in.
6. Validated `Autopsy` JSON returns to the client, which renders verdict → full dissection.

## Key decisions

- **LLM:** Claude (Anthropic). Default `claude-sonnet-4-6` for speed/cost on the paste-box path;
  `claude-opus-4-8` available for deep dissections. Model id is configurable via env.
- **Structured output:** forced tool-use so the model must return schema-valid JSON.
- **DB:** SQLite for dev and the event; migrate to Postgres when crowdsourcing scales.
- **Privacy:** raw inputs are sensitive. Store only what reverse-lookup needs (normalized
  indicators + verdict), never full message bodies, unless the user opts in to share an example.
- **Markdown-first:** prompts, schema spec, and local taxonomy are markdown so non-engineers can
  read and improve them.

## Non-goals (for now)
- No user accounts in the event MVP (anonymous; Survivor Score is local-storage first).
- No real-time email/SMS interception — user brings the item to us.
