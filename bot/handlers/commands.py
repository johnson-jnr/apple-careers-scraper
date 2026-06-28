from telegram import Update
from telegram.ext import ContextTypes

from bot.db import add_subscriber, remove_subscriber


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Welcome! Use /subscribe to receive daily Apple job alerts, "
        "or /unsubscribe to stop."
    )


async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    conn = context.bot_data["db_conn"]
    added = await add_subscriber(conn, chat_id)
    if added:
        await update.message.reply_text("You're subscribed! You'll receive daily Apple job alerts.")
    else:
        await update.message.reply_text("You're already subscribed.")


async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    conn = context.bot_data["db_conn"]
    removed = await remove_subscriber(conn, chat_id)
    if removed:
        await update.message.reply_text("You've been unsubscribed.")
    else:
        await update.message.reply_text("You weren't subscribed.")
