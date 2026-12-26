#!/usr/bin/env python3
"""Run the WorldWeatherWeb travel weather Telegram bot (long polling).

Usage:
    TELEGRAM_BOT_TOKEN=123456:ABC... python3 bot.py

The token comes from the environment only — never commit it. Create a bot
(free) by messaging @BotFather on Telegram and sending /newbot.
"""
import os
import sys
import time

from weatherbot.app import handle_update
from weatherbot.data import load_places
from weatherbot.telegram import TelegramClient


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        sys.exit("Set TELEGRAM_BOT_TOKEN in the environment first "
                 "(see README.md). The token is never read from a file.")
    places = load_places()
    client = TelegramClient(token)
    print(f"Loaded {len(places)} destinations. Polling Telegram… (Ctrl+C to stop)")
    offset = None
    while True:
        try:
            for update in client.get_updates(offset=offset):
                offset = update["update_id"] + 1
                handle_update(update, client, places)
        except KeyboardInterrupt:
            print("\nStopped.")
            return
        except Exception as exc:  # keep polling through transient API errors
            print(f"Polling error: {exc}; retrying in 5s", file=sys.stderr)
            time.sleep(5)


if __name__ == "__main__":
    main()
