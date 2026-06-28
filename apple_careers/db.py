CREATE_JOBS_TABLE_SQL = """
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

CREATE_SUBSCRIBERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS subscribers (
    chat_id BIGINT PRIMARY KEY,
    subscribed_at TIMESTAMPTZ DEFAULT NOW()
)
"""

UPSERT_JOB_SQL = """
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

GET_SUBSCRIBERS_SQL = "SELECT chat_id FROM subscribers"


async def create_tables(conn) -> None:
    async with conn.cursor() as cur:
        await cur.execute(CREATE_JOBS_TABLE_SQL)
        await cur.execute(CREATE_SUBSCRIBERS_TABLE_SQL)


async def upsert_job(conn, item: dict) -> None:
    async with conn.cursor() as cur:
        await cur.execute(UPSERT_JOB_SQL, item)


async def get_subscribers(conn) -> list[int]:
    async with conn.cursor() as cur:
        await cur.execute(GET_SUBSCRIBERS_SQL)
        rows = await cur.fetchall()
        return [row[0] for row in rows]
