# AUTHentic Bots (M6)

Chat front-ends over the same autopsy engine. Forward a scam, get an autopsy back — the most
natural channel for a WhatsApp/Telegram-heavy audience.

## Telegram (built)

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. From `backend/` (with deps installed):
   ```bash
   TELEGRAM_BOT_TOKEN=123456:ABC... python -m app.bots.telegram
   ```
3. Message your bot: send `/start`, then forward any text, **screenshot**, or **voice note**.

- Long-polling — no public webhook or HTTPS needed for dev.
- Reuses `run_autopsy` directly, so it gets verdicts, the Scammer's Script, reverse-lookup, and
  (if `ANTHROPIC_API_KEY` is unset) mock mode for free.
- Images use Claude vision; voice notes need the optional `faster-whisper` (otherwise the bot
  politely asks for text).

## WhatsApp (next)
Same engine, via the WhatsApp Cloud API or Twilio. Plan: a FastAPI webhook route that maps
inbound messages to `AutopsyRequest` and replies with `autopsy_to_html` adapted to WhatsApp
formatting. The renderer in `format.py` is intentionally channel-agnostic to make this easy.
