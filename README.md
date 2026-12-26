# Travel Weather Bot — WorldWeatherWeb (Telegram)

![WorldWeatherWeb](https://img.shields.io/badge/WorldWeatherWeb-climate%20data-0b3d66) ![License](https://img.shields.io/badge/license-see%20LICENSE-green) ![Destinations](https://img.shields.io/badge/destinations-158-blue)

> Free travel-weather tools and climate data from [WorldWeatherWeb](https://worldweatherweb.com) · [WordPress plugin](https://wordpress.org/plugins/worldweatherweb-climate-widget/) · [Widget picker](https://worldweatherweb.com/widget/)


A Telegram bot that answers travel-weather questions from bundled
[WorldWeatherWeb](https://worldweatherweb.com/) climate normals — 158
destinations × 12 months, no external API calls, no database, Python
standard library only.

Ask it:

- `Bali in March` → average high/low, rain days, humidity, sunshine,
  comfort score, best months, and the full guide link
  ([worldweatherweb.com/weather/bali/march/](https://worldweatherweb.com/weather/bali/march/))
- `best time to visit Lisbon` → top 3 months ranked by comfort score
  (ties: fewer rain days, then less rain) plus the weakest month
- `/weather Tokyo October`, `/best Iceland`, `/help`

Also from WorldWeatherWeb: the free
[WordPress climate widget plugin](https://wordpress.org/plugins/worldweatherweb-climate-widget/) for
adding the same climate cards to a WordPress site.

## Run it (free)

1. On Telegram, message **@BotFather**, send `/newbot`, and follow the
   prompts. BotFather gives you a token — creating a bot is free.
2. Clone this repo and run (Python 3.10+, no dependencies to install):

   ```sh
   TELEGRAM_BOT_TOKEN='123456:ABC-your-token' python3 bot.py
   ```

   The token is read **only** from the `TELEGRAM_BOT_TOKEN` environment
   variable (see `.env.example`); it is never read from a file and must
   never be committed.
3. Message your bot `Bali in March`.

The bot long-polls Telegram, so it runs anywhere Python runs — a laptop, a
small VPS, a free-tier worker. One process serves all chats; answers come
from `data/destinations.json` in memory.

## Data

`data/destinations.json` is generated from the WorldWeatherWeb
climate-normals dataset (NASA POWER 2001–2020 climatology; sunshine from
Meteostat where available, otherwise a NASA-derived proxy). Country and
US-state rows represent one named locality, which the bot states in its
reply. Rebuild it with:

```sh
python3 tools/build-data.py [path-to-worldweatherweb-climate-normals.csv]
```

## Tests

Parser, formatter and Telegram handling are tested with the network fully
mocked — no token needed:

```sh
python3 -m unittest discover -s tests -v
```

## WhatsApp — not implemented, owner's decision

A WhatsApp version is deliberately **not** included. Unlike Telegram
(free, instant via BotFather), WhatsApp requires, exactly:

- A **Meta developer app** with the WhatsApp Business Platform product,
  tied to a Meta Business account (business verification may be requested).
- A **dedicated phone number** that is not registered on the WhatsApp or
  WhatsApp Business apps (or migrating a number off them).
- A **public HTTPS webhook** endpoint (this bot's long-polling model does
  not transfer; a small web service would be needed).
- Message-template approval for messages outside the 24-hour
  customer-service window, and Meta's per-conversation pricing beyond the
  free monthly allowance — a cost decision.

That is a decision for the WorldWeatherWeb owner; the parser/formatter in
`weatherbot/` is channel-agnostic, so a WhatsApp adapter would only replace
`weatherbot/telegram.py` and the polling loop in `bot.py`.

## License

[MIT](LICENSE). Climate figures are WorldWeatherWeb's published normals;
attribution to [worldweatherweb.com](https://worldweatherweb.com/) is
appreciated when you reuse them.