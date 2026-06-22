"""AUTHentic Telegram bot.

Forward or paste a suspicious message (text, screenshot, or voice note) to the bot and it
replies with a forensic autopsy. Uses long-polling (no public webhook needed), reuses the
autopsy engine directly, and depends only on httpx (already required).

Run:  TELEGRAM_BOT_TOKEN=123:abc python -m app.bots.telegram
"""

from __future__ import annotations

import base64
import logging
import os
import sys

import httpx

from app.bots.format import autopsy_to_html
from app.schemas.autopsy import AutopsyRequest
from app.services.autopsy_engine import run_autopsy
from app.services.transcribe import TranscriptionUnavailable

log = logging.getLogger("authentic.telegram")

WELCOME = (
    "🔬 <b>AUTHentic — Scam Autopsy</b>\n\n"
    "Forward me any suspicious message, link, screenshot, or voice note. "
    "I'll tell you if it's a scam, exactly how it works, and what to do — in seconds."
)


class TelegramBot:
    def __init__(self, token: str) -> None:
        self.api = f"https://api.telegram.org/bot{token}"
        self.file_api = f"https://api.telegram.org/file/bot{token}"
        self.client = httpx.Client(timeout=60)

    def _call(self, method: str, **params):
        r = self.client.post(f"{self.api}/{method}", json=params)
        r.raise_for_status()
        return r.json().get("result")

    def send(self, chat_id: int, text: str) -> None:
        # Telegram caps messages at 4096 chars.
        self._call("sendMessage", chat_id=chat_id, text=text[:4096], parse_mode="HTML")

    def _download_b64(self, file_id: str, mime_prefix: str) -> str:
        info = self._call("getFile", file_id=file_id)
        path = info["file_path"]
        data = self.client.get(f"{self.file_api}/{path}").content
        return f"data:{mime_prefix};base64,{base64.b64encode(data).decode()}"

    def handle(self, msg: dict) -> None:
        chat_id = msg["chat"]["id"]
        try:
            if "text" in msg and msg["text"].startswith("/start"):
                self.send(chat_id, WELCOME)
                return

            if msg.get("photo"):
                largest = msg["photo"][-1]["file_id"]  # last = highest resolution
                req = AutopsyRequest(content=self._download_b64(largest, "image/jpeg"), content_type="image")
            elif msg.get("voice") or msg.get("audio"):
                node = msg.get("voice") or msg["audio"]
                req = AutopsyRequest(content=self._download_b64(node["file_id"], "audio/ogg"), content_type="audio")
            elif msg.get("text"):
                req = AutopsyRequest(content=msg["text"], content_type="text")
            else:
                self.send(chat_id, "Send me text, a screenshot, or a voice note to dissect.")
                return

            self._call("sendChatAction", chat_id=chat_id, action="typing")
            autopsy = run_autopsy(req)
            self.send(chat_id, autopsy_to_html(autopsy))
        except TranscriptionUnavailable:
            self.send(chat_id, "I can't transcribe audio yet — please paste the text instead.")
        except Exception:  # noqa: BLE001
            log.exception("autopsy failed")
            self.send(chat_id, "Sorry, I couldn't dissect that. Please try again.")

    def poll_forever(self) -> None:
        offset = 0
        log.info("AUTHentic Telegram bot started (long-polling).")
        while True:
            try:
                updates = self._call("getUpdates", offset=offset, timeout=50) or []
            except Exception:  # noqa: BLE001 — network blips shouldn't kill the loop
                log.warning("getUpdates failed; retrying")
                continue
            for upd in updates:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or upd.get("channel_post")
                if msg:
                    self.handle(msg)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        sys.exit("Set TELEGRAM_BOT_TOKEN (get one from @BotFather).")
    TelegramBot(token).poll_forever()


if __name__ == "__main__":
    main()
