# Development

Markdown-first, monorepo, fast feedback. This doc is how you run and extend AUTHentic.

## Layout

```
AUTHentic/
├── backend/    FastAPI engine (Python 3.12)
├── webapp/     React + TS + Vite        (M1)
├── extension/  WXT + React              (M5)
├── shared/     JSON schema + TS types   (the autopsy contract)
└── docs/       all design docs (markdown)
```

## Backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate        # Windows (Git Bash);  .venv\Scripts\activate on PowerShell
pip install -r requirements.txt
cp .env.example .env                 # add ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8200
```

> We use port **8200**, not 8000: on some Windows setups 8000 is in a reserved/excluded port
> range and the bind fails. The web app dev proxy points at 8200.

- Interactive API docs: <http://127.0.0.1:8200/docs>
- Health check: <http://127.0.0.1:8200/health>
- Try an autopsy without a key: the engine runs in **mock mode** if `ANTHROPIC_API_KEY` is unset,
  returning a canned-but-realistic autopsy so the UI can be built independently.

### Tests
```bash
cd backend
pytest
```

## Web app (from M1)
```bash
cd webapp
npm install
npm run dev                          # Vite dev server, proxies /api to the backend
```

## Conventions

- **The autopsy schema is sacred.** Change `backend/app/schemas/autopsy.py` first, regenerate
  `shared/schema`, then update clients. Never let a client invent fields.
- **Prompts live in `backend/app/prompts/*.md`** — iterate them as markdown, not buried in code.
- **Local scam knowledge lives in `docs/LOCAL_CONTEXT.md`** — add patterns there; the engine reads it.
- **Secrets via `.env` only.** Never commit keys. `.env` is git-ignored; `.env.example` documents
  the variables.
- **Privacy:** do not log raw user inputs. Reverse-lookup stores normalized indicators, not bodies.

## Environment variables (backend)

| Var | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | _(unset → mock mode)_ | Claude API key |
| `AUTOPSY_MODEL` | `claude-sonnet-4-6` | Model for the paste-box path |
| `AUTOPSY_MODEL_DEEP` | `claude-opus-4-8` | Optional deeper dissections |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |
| `DATABASE_URL` | `sqlite:///./authentic.db` | Reports DB (M4) |

## Commit hygiene
Small, focused commits. Branch off `main`. Keep docs in step with code in the same commit.
