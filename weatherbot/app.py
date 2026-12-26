"""Update handling: Telegram update dict -> reply via the client.

Kept separate from polling so tests can drive it with a mocked client.
"""
from .formatter import HELP_TEXT, format_answer
from .parser import parse_query, suggestions


def reply_text(text, places):
    stripped = (text or "").strip()
    command = stripped.split()[0].lower().split("@")[0] if stripped else ""
    if command in ("/start", "/help"):
        return HELP_TEXT
    query = parse_query(stripped, places)
    if query is None:
        hints = suggestions(stripped, places)
        hint = f" Did you mean: {', '.join(hints)}?" if hints else ""
        return ("I cover 158 destinations — try “Bali in March” or "
                f"“best time to visit Lisbon”.{hint}")
    return format_answer(query)


def handle_update(update, client, places):
    message = update.get("message") or update.get("edited_message") or {}
    chat_id = (message.get("chat") or {}).get("id")
    text = message.get("text")
    if chat_id is None or not text:
        return None
    return client.send_message(chat_id, reply_text(text, places))
