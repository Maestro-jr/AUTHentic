# AUTHentic Browser Extension (M5) ✅

Right-click any selected text → **"Autopsy this with AUTHentic 🔬"**, or click the toolbar icon
to paste a scam. Built with **WXT + React**, targeting Chrome (MV3) and Firefox (MV2) from one
codebase, and it **reuses the web app's components and types** (`@webapp/*` alias) so the UI never
drifts from the web app.

## How it works
- **Popup** (`entrypoints/popup`) — the paste box + full autopsy, reusing `PasteBox`,
  `VerdictBanner`, and `AutopsyReport` from [`../webapp/src`](../webapp/src). Supports text,
  screenshots, and voice notes.
- **Background** (`entrypoints/background.ts`) — registers the right-click context menu, and
  receives "dissect this link" messages from the content script; opens the popup to dissect.
- **Content script** (`entrypoints/content.ts`) — on every page, flags the classic phishing
  tell: a link whose visible text shows one domain but actually points to another. Adds a ⚠️
  badge that runs an autopsy of the real link on click.
- Talks to the backend **directly** (no dev proxy), so the API base is an absolute URL.

## Run it

1. Start the backend (see [`../backend/README.md`](../backend/README.md)) — it listens on
   `http://127.0.0.1:8200`, which is in the extension's `host_permissions`.
2. Dev (hot-reload, opens a browser with the extension loaded):
   ```bash
   npm install
   npm run dev            # Chrome
   npm run dev:firefox    # Firefox
   ```
3. Or load a production build manually:
   ```bash
   npm run build          # → .output/chrome-mv3
   ```
   Then in Chrome: `chrome://extensions` → enable **Developer mode** → **Load unpacked** →
   select `.output/chrome-mv3`.

Point the extension at a deployed backend by setting `VITE_API_BASE` at build time:
```bash
VITE_API_BASE=https://api.your-domain.com npm run build
```
(Remember to add that origin to `host_permissions` in `wxt.config.ts`.)

## Note on dependency versions
`package.json` pins **Vite 6** and **@vitejs/plugin-react 4** via `overrides`. WXT's React module
otherwise pulls bleeding-edge Vite 8 (which bundles `rolldown`, whose Windows native binary fails
to install). Vite 6 matches the web app and builds cleanly on Windows.

## Not yet (later in M5)
- Toolbar icons (currently uses WXT's default).
- A side panel instead of a popup window for the context-menu flow.
