# AUTHentic Backend — the Scam Autopsy Engine

FastAPI service that turns a suspicious message into a structured forensic **autopsy**.

## Run

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows Git Bash;  .venv\Scripts\Activate.ps1 on PowerShell
pip install -r requirements.txt
cp .env.example .env              # add ANTHROPIC_API_KEY (optional — see mock mode)
uvicorn app.main:app --reload --port 8200
```

> Port 8200, not 8000: on some Windows machines port 8000 falls inside a reserved/excluded
> range (Hyper-V / WinNAT) and the bind is refused. 8200 is what the web app's dev proxy expects.

- Swagger UI: <http://127.0.0.1:8200/docs>
- Health: <http://127.0.0.1:8200/health>

**Mock mode:** with no `ANTHROPIC_API_KEY`, the engine returns a realistic canned autopsy so the
frontend can be built without a key or token spend. `/health` shows `"mode": "mock"`.

## Try it

```bash
curl -X POST http://127.0.0.1:8200/api/v1/autopsy \
  -H "Content-Type: application/json" \
  -d '{"content":"Your MTN account will be blocked in 2 hours, verify at http://mtn-verify.net","content_type":"text"}'
```

## Test

```bash
pytest          # runs in mock mode, no key needed
```

## Layout

```
app/
├── main.py                 FastAPI app + CORS + /health
├── config.py               env settings (+ mock_mode)
├── routes/autopsy.py       POST /api/v1/autopsy
├── schemas/autopsy.py      Autopsy Pydantic model — SOURCE OF TRUTH for output shape
├── services/
│   ├── autopsy_engine.py   prompt build + Claude forced-tool-use + mock
│   ├── indicators.py       extract urls/phones/domains/emails/amounts
│   └── local_context.py    the local-context brain (Cameroonian scam patterns)
└── prompts/autopsy_system.md   the system prompt (edit as markdown)
```

See [`../docs/AUTOPSY_SCHEMA.md`](../docs/AUTOPSY_SCHEMA.md) for the output contract.
