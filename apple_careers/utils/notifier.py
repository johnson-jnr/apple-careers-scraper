import logging

from telegram import Bot, LinkPreviewOptions

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


async def send_telegram_alerts(token: str, chat_ids: list[int], message: str) -> None:
    if not chat_ids:
        logger.info("No subscribers to notify.")
        return

    async with Bot(token=token) as bot:
        for chat_id in chat_ids:
            try:
                await bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode="HTML",
                    link_preview_options=LinkPreviewOptions(is_disabled=True),
                )
            except Exception:
                logger.exception("Failed to send alert to chat_id=%s", chat_id)

    logger.info("Sent alerts to %d subscriber(s).", len(chat_ids))
