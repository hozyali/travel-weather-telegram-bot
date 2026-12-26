"""Minimal Telegram Bot API client (standard library only).

The HTTP opener is injectable so tests can mock the network completely.
"""
import json
import urllib.request

API_BASE = "https://api.telegram.org"


class TelegramClient:
    def __init__(self, token, opener=None):
        if not token:
            raise ValueError("Telegram bot token is empty")
        self._token = token
        self._opener = opener or urllib.request.urlopen

    def _call(self, method, payload):
        request = urllib.request.Request(
            f"{API_BASE}/bot{self._token}/{method}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"})
        with self._opener(request) as response:
            body = json.loads(response.read().decode("utf-8"))
        if not body.get("ok"):
            raise RuntimeError(f"Telegram {method} failed: {body}")
        return body["result"]

    def get_updates(self, offset=None, timeout=30):
        payload = {"timeout": timeout}
        if offset is not None:
            payload["offset"] = offset
        return self._call("getUpdates", payload)

    def send_message(self, chat_id, text):
        return self._call("sendMessage", {
            "chat_id": chat_id, "text": text,
            "disable_web_page_preview": True})
