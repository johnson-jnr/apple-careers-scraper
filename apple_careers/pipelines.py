import logging
import psycopg

from apple_careers.db import create_tables, get_subscribers, upsert_job
from apple_careers.utils.insights import get_insight
from apple_careers.utils.notifier import send_telegram_alerts
from apple_careers.utils.summary import build_summary

logger = logging.getLogger(__name__)


class PostgresPipeline:
    def __init__(
        self,
        db_url: str,
        telegram_token: str,
        admin_chat_id: int,
        openai_api_key: str = "",
    ):
        self.db_url = db_url
        self.telegram_token = telegram_token
        self.admin_chat_id = admin_chat_id
        self.openai_api_key = openai_api_key
        self.conn = None
        self.items: list[dict] = []

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            db_url=crawler.settings.get("POSTGRES_URL"),
            telegram_token=crawler.settings.get("TELEGRAM_BOT_TOKEN"),
            admin_chat_id=crawler.settings.get("TELEGRAM_ADMIN_CHAT_ID"),
            openai_api_key=crawler.settings.get("OPENAI_API_KEY", ""),
        )

    async def open_spider(self, spider) -> None:
        self.conn = await psycopg.AsyncConnection.connect(self.db_url, autocommit=True)
        await create_tables(self.conn)
        logger.info("PostgresPipeline: connected and tables ready")

    async def process_item(self, item, spider):
        await upsert_job(self.conn, dict(item))
        self.items.append(dict(item))
        return item

    async def close_spider(self, spider) -> None:
        try:
            if not self.items:
                logger.info("No items scraped, skipping alert.")
            else:
                chat_ids = await get_subscribers(self.conn)
                if not chat_ids:
                    logger.info("No subscribers, skipping alert.")
                else:
                    date = self.items[0].get("date", "")
                    insight = (
                        await get_insight(self.openai_api_key, self.items, date)
                        if self.openai_api_key
                        else ""
                    )
                    message, unmapped = build_summary(self.items, date, insight)
                    await send_telegram_alerts(self.telegram_token, chat_ids, message)
                    if unmapped:
                        dm = (
                            f"⚠️ Unmapped locations — update location_map.py:\n"
                            + "\n".join(unmapped)
                        )
                        await send_telegram_alerts(
                            self.telegram_token, [self.admin_chat_id], dm
                        )
        finally:
            await self.conn.close()
            logger.info("PostgresPipeline: connection closed")
