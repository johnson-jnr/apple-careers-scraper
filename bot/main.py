import logging

import psycopg
from environs import Env
from telegram.ext import Application, CommandHandler

from bot.db import create_table
from bot.handlers.commands import start, subscribe, unsubscribe

env = Env()
env.read_env()

logger = logging.getLogger(__name__)


async def post_init(application: Application) -> None:
    conn = await psycopg.AsyncConnection.connect(env("POSTGRES_URL"), autocommit=True)
    await create_table(conn)
    application.bot_data["db_conn"] = conn
    logger.info("Bot started. DB connected and subscribers table ready.")


async def post_shutdown(application: Application) -> None:
    conn = application.bot_data.get("db_conn")
    if conn:
        await conn.close()
        logger.info("DB connection closed.")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    app = (
        Application.builder()
        .token(env("TELEGRAM_BOT_TOKEN"))
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("subscribe", subscribe))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe))

    app.run_polling()


if __name__ == "__main__":
    main()
