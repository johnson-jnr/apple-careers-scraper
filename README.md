# Apple Careers

<img src="assets/telegram-bot-avatar.png" width="120" alt="Apple Jobs bot avatar" />

![Daily summary in Telegram](assets/telegram-daily-summary.png)

## Local setup

Requires Python 3.12+, [uv](https://docs.astral.sh/uv/) and a Postgres database.

```bash
uv sync
uv run playwright install chromium
```

Create a `.env` file:

```env
DEBUG=false
POSTGRES_URL=postgresql://user:password@localhost:5432/apple_careers
TELEGRAM_BOT_TOKEN=
TELEGRAM_ADMIN_CHAT_ID=
OPENAI_API_KEY=
```

Start the bot (handles `/start`, `/subscribe`, `/unsubscribe`):

```bash
uv run python -m bot.main
```

Run the crawler (this is what the cron job triggers):

```bash
uv run scrapy crawl jobs_apple
```
