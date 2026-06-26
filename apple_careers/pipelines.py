import psycopg


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    department TEXT,
    location TEXT,
    date TEXT,
    url TEXT UNIQUE NOT NULL,
    description TEXT,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
)
"""

UPSERT_SQL = """
INSERT INTO jobs (title, department, location, date, url, description)
VALUES (%(title)s, %(department)s, %(location)s, %(date)s, %(url)s, %(description)s)
ON CONFLICT (url) DO UPDATE SET
    title = EXCLUDED.title,
    department = EXCLUDED.department,
    location = EXCLUDED.location,
    date = EXCLUDED.date,
    description = EXCLUDED.description,
    scraped_at = NOW()
"""


class PostgresPipeline:
    def __init__(self, db_url):
        self.db_url = db_url
        self.conn = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(db_url=crawler.settings.get("POSTGRES_URL"))

    async def open_spider(self, spider):
        self.conn = await psycopg.AsyncConnection.connect(self.db_url, autocommit=True)
        async with self.conn.cursor() as cur:
            await cur.execute(CREATE_TABLE_SQL)
        spider.logger.info("PostgresPipeline: connected and table ready")

    async def process_item(self, item, spider):
        async with self.conn.cursor() as cur:
            await cur.execute(UPSERT_SQL, dict(item))
        return item

    async def close_spider(self, spider):
        if self.conn:
            await self.conn.close()
            spider.logger.info("PostgresPipeline: connection closed")
