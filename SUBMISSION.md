# AUTHentic — Hackathon Submission Pack

Copy-paste materials for the submission form, plus the demo-video script.

---

## Project Name
**AUTHentic — The Scam Autopsy Engine**

---

## Project Description (≈330 words)

AUTHentic — The Scam Autopsy Engine is a web-based cybersecurity tool that does something no
filter does: it explains *why* a scam is dangerous and *why it almost worked on you*, turning
every near-miss into a lesson that makes you permanently harder to fool.

Most security tools give a binary verdict — safe or dangerous. AUTHentic performs a forensic
autopsy. You paste any suspicious message — an SMS, email, WhatsApp text, a screenshot, a link,
even a voice note — and in seconds it returns a colour-coded verdict (SAFE / SUSPICIOUS / DANGER)
with a calibrated confidence score, followed by a full dissection: the **cause of death** (the
attack type), the **murder weapon** (the exact technical mechanism), the **motive** (what the
attacker wants), the **psychological tricks** being used (urgency, authority, fear), a
step-by-step **"time of death"** of what would have happened if you complied, and — its signature
feature — the **Scammer's Script**: the entire trap retold from the attacker's point of view. It
ends with a clear **antidote**: exactly what to do now.

AUTHentic is built for the people most targeted and least served by global tools. Its
**local-context brain** is tuned for the scams that actually circulate in Cameroon — MTN and
Orange Money impersonations, fake prize and scholarship offers, mobile-money reversal cons — and
it answers in **English, French, or Pidgin** so a worried parent can understand. A
**crowdsourced reverse-lookup** means a link or number reported by one user warns the next; a
**shareable autopsy card** spreads protection through WhatsApp; and a **Survivor Score**
gamifies vigilance.

It ships as three surfaces over one engine: a **web app**, a **browser extension** that flags
fake links on any page and dissects selected text, and a **Telegram bot**. Under the hood: a
Python FastAPI engine calling a large language model with strict structured output, indicator
extraction, and a crowdsource database — all open source.

AUTHentic doesn't just protect users once. It graduates them into defenders.

---

## Live Website URL
`https://themes-shops-proposal-transparent.trycloudflare.com`

> ⚠️ This is a Cloudflare quick-tunnel to a locally-running server — it only works while the
> machine and tunnel are running, and the URL changes on restart. For judging, either keep it
> running, regenerate it just before submitting (and paste the fresh URL), or deploy durably with
> the included Docker setup (see `docs/DEPLOYMENT.md`).

---

## Public Source Code Repository
`https://github.com/<your-username>/AUTHentic`  ← create & push first (see below)

---

## Technologies Used

- **Frontend:** React 18, TypeScript, Vite
- **Browser extension:** WXT (Chrome MV3 + Firefox MV2), sharing the web app's React components
- **Backend:** Python 3.12, FastAPI, Pydantic, Uvicorn
- **AI engine:** Groq (Llama 3.3 70B) via OpenAI-compatible API with JSON-mode structured output;
  pluggable Anthropic Claude support; a type-coercion layer guarantees schema-valid output
- **Data:** SQLite — crowdsourced scam reports + reverse-lookup
- **Other surfaces:** Telegram bot (httpx long-polling); image OCR via LLM vision; optional voice-
  note transcription (faster-whisper)
- **Infra / deploy:** Docker, docker-compose, Cloudflare Tunnel (live demo), Nginx (static webapp)
- **Testing:** pytest (11 passing tests)

---

## Installation & Usage (short form)

```bash
# 1. Backend (the engine)
cd backend
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -r requirements.txt
copy .env.example .env                              # add GROQ_API_KEY=gsk_...
uvicorn app.main:app --host 0.0.0.0 --port 8300     # serves API + web app

# 2. Open http://127.0.0.1:8300

# (Optional) public URL:
npx -y cloudflared tunnel --url http://127.0.0.1:8300
```
Full details: `README.md`, `docs/DEVELOPMENT.md`, `docs/DEPLOYMENT.md`.

---

## Why it scores on the judging criteria

- **Innovation (25%)** — reframes detection as *education*; the Scammer's Script + "explain it to
  my mother" Pidgin mode are genuinely novel.
- **Technical Complexity (25%)** — one engine, three clients (web, extension, bot); LLM structured
  output with a coercion layer; indicator extraction; crowdsourced reverse-lookup DB.
- **Security Impact (20%)** — teaches users to recognise attacks for life; crowdsource means each
  report protects the next victim; tuned for the local threat landscape.
- **User Experience (15%)** — 3-second verdict, depth on demand, multilingual, share cards.
- **Presentation & Documentation (15%)** — full markdown docs, architecture, schema, roadmap.

---

## Demo Video Script (2–5 min) — exact actions

> Record at 1080p. Have the backend + tunnel already running before you hit record. Speak calmly;
> let the screen do the work. Times are targets.

### Shot 1 — The hook (0:00–0:25)
- **On camera or voiceover over a black slide with the logo:**
  "Every day people lose their savings to a single text message. Most security apps just say
  'this is spam.' But they never tell you *why* — so you fall for the next one. Meet AUTHentic:
  the Scam Autopsy Engine."

### Shot 2 — Open the live site (0:25–0:45)
- **Open your browser.** Go to the live URL. Let the homepage load on screen.
- **Voiceover:** "It's a live web app. You bring it any scam that almost got you."
- **Hover the mouse** slowly over the paste box and the language dropdown so viewers see them.

### Shot 3 — Run a real autopsy (0:45–1:45)
- **Click the paste box.** Type (or paste) a real-looking scam, e.g.:
  *"Dear customer, your MTN account will be blocked in 2 hours. Verify now at
  http://mtn-verify.net and pay 500 FCFA to keep your number."*
- **Click "Run the autopsy."** Wait for the result.
- When the big **DANGER** verdict appears, **say:** "In three seconds — a verdict, and how sure it
  is."
- **Slowly scroll down.** As each section appears, name it:
  - **Hover** over Cause of death / Murder weapon / Motive: "What it is, how it works, what they want."
  - **Hover** over the **Scammer's Script** timeline: "This is the killer feature — the whole trap,
    told from the *attacker's* side. People screenshot this and send it to family."
  - **Hover** over The psychological tricks: "It names the exact manipulation — urgency, authority,
    fear — so you spot it next time."
  - **Hover** over The antidote: "And exactly what to do right now."

### Shot 4 — Pidgin / "explain it to my mother" (1:45–2:20)
- **Scroll back to the top.** In the **"Answer in"** dropdown, **select "Pidgin."**
- **Click "Run the autopsy"** again.
- When it returns, **highlight the simple explanation with your cursor** and **say:** "And because
  the people most targeted aren't always reading English tech-speak — it explains the same scam in
  Pidgin." (Read one line aloud.)

### Shot 5 — Crowdsource + share (2:20–2:55)
- **Click "🚩 Report to protect others."** When it says *"Reported — thank you,"* **say:**
  "Every report feeds a shared database — the next person who gets this link is warned
  automatically."
- **Click "📤 Share this autopsy."** Show the downloaded card image briefly. **Say:** "And every
  autopsy becomes a shareable card that protects whoever you send it to."

### Shot 6 — The browser extension (2:55–3:30)  *(optional but strong)*
- **Switch to a browser window with the extension loaded.** On any page, **right-click some
  selected text** → choose **"Autopsy this with AUTHentic."** Show the popup dissecting it.
- **Say:** "Same engine, everywhere you browse — it even flags fake links on the page before you
  click."

### Shot 7 — Under the hood + close (3:30–4:15)
- **Show the GitHub repo** (the file tree) for 3–4 seconds, or the architecture diagram in
  `docs/ARCHITECTURE.md`.
- **Voiceover:** "It's open source — a FastAPI engine, a React web app, a browser extension and a
  Telegram bot, all sharing one brain, powered by a large language model with a local-context
  scam database for Cameroon."
- **Final slide (logo + URL):** "AUTHentic. It doesn't just protect you once — it makes you
  permanently harder to fool. Thank you."

### Screenshot shot-list (grab these while recording)
1. Homepage with the empty paste box.
2. The big **DANGER** verdict banner + confidence.
3. The **Scammer's Script** timeline.
4. The **Pidgin** explanation.
5. The browser-extension popup showing an autopsy.
6. (Optional) The shareable autopsy card image.
