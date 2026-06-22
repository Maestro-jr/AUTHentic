"""Render an Autopsy as a chat message (Telegram HTML). Shared by bot front-ends."""

from __future__ import annotations

from html import escape

from app.schemas.autopsy import Autopsy

_EMOJI = {"SAFE": "✅", "SUSPICIOUS": "⚠️", "DANGER": "🛑"}


def autopsy_to_html(a: Autopsy) -> str:
    lines: list[str] = []
    lines.append(f"{_EMOJI.get(a.verdict.value, '')} <b>{a.verdict.value}</b> · {a.confidence}% sure")
    if a.confidence_note:
        lines.append(f"<i>{escape(a.confidence_note)}</i>")
    lines.append("")
    lines.append(f"<b>Cause of death:</b> {escape(a.cause_of_death)}")
    if a.murder_weapon:
        lines.append(f"<b>Weapon:</b> {escape(a.murder_weapon)}")
    if a.motive:
        lines.append(f"<b>They want:</b> {escape(a.motive)}")

    if a.scammers_script:
        lines.append("")
        lines.append("<b>🎭 The scammer's script</b>")
        for i, step in enumerate(a.scammers_script, 1):
            lines.append(f"{i}. {escape(step)}")

    if a.psychological_tricks:
        tricks = ", ".join(escape(t.name) for t in a.psychological_tricks)
        lines.append("")
        lines.append(f"<b>🧠 Tricks used:</b> {tricks}")

    if a.antidote:
        lines.append("")
        lines.append("<b>💊 Do this now</b>")
        for step in a.antidote:
            lines.append(f"• {escape(step.action)}")

    flagged = [i for i in a.indicators if (i.reported_count or 0) > 0]
    if flagged:
        lines.append("")
        lines.append("<b>🔎 Seen before</b>")
        for i in flagged:
            lines.append(f"• <code>{escape(i.value)}</code> — reported {i.reported_count}×")

    if a.explain_simple:
        lines.append("")
        lines.append(f"🧓 <i>{escape(a.explain_simple)}</i>")

    return "\n".join(lines)
