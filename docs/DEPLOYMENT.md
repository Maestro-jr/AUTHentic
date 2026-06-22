# Deployment

Three ways to get AUTHentic online, simplest first.

## 1. Whole stack with Docker Compose (easiest for a demo / the event)

```bash
# From the repo root, with your key in the environment (or a .env file beside compose):
ANTHROPIC_API_KEY=sk-ant-... docker compose up --build
```

- Web app → <http://localhost:8080>  (nginx proxies `/api` + `/health` to the backend, so no CORS)
- Backend → <http://localhost:8000/docs>
- The reports DB persists in the `authentic_data` volume.

Without `ANTHROPIC_API_KEY` the backend runs in **mock mode** — perfect for a UI-only demo.

## 2. Managed hosts (production)

**Backend** (Render / Railway / Fly.io) — point it at `backend/`, which has a `Dockerfile`:
- It honours `$PORT`.
- Set env: `ANTHROPIC_API_KEY`, `AUTOPSY_MODEL`, and `CORS_ORIGINS` = your web app's URL
  (e.g. `https://authentic.example.com`).
- For persistent crowdsource data set `DATABASE_URL` to a mounted volume path, or migrate to
  Postgres (see below).

**Web app** (Netlify / Vercel / Cloudflare Pages) — static build of `webapp/`:
- Build command: `npm run build`, publish dir: `dist`.
- Set build env `VITE_API_BASE=https://your-backend-url` (baked in at build time).
- Because this calls the backend cross-origin, the backend's `CORS_ORIGINS` must include the
  web app origin.

## 3. Browser extension
Built artifacts are static; you don't "deploy" them, you publish them:
- `cd extension && VITE_API_BASE=https://your-backend-url npm run build` → `.output/chrome-mv3`.
- Zip with `npm run zip` and upload to the Chrome Web Store / Firefox Add-ons.
- Add your backend origin to `host_permissions` in `wxt.config.ts` first.

## Scaling notes
- **DB:** SQLite is fine for the event and early crowdsourcing. When reports grow, switch
  `DATABASE_URL` to Postgres and port `app/services/store.py` (it's deliberately small).
- **Audio:** the optional `faster-whisper` engine downloads a model on first use — bake it into
  the backend image (add to `requirements.txt`) if you want audio in production.
- **Secrets:** only ever via env / platform secret store. `.env` is git-ignored.
- **Privacy:** the engine stores normalized indicators, never raw message bodies. Keep it that way.
