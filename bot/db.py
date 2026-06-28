CREATE_SUBSCRIBERS_SQL = """
CREATE TABLE IF NOT EXISTS subscribers (
    chat_id BIGINT PRIMARY KEY,
    subscribed_at TIMESTAMPTZ DEFAULT NOW()
)
"""
ADD_SUBSCRIBER_SQL = (
    "INSERT INTO subscribers (chat_id) VALUES (%s) ON CONFLICT DO NOTHING"
)
REMOVE_SUBSCRIBER_SQL = "DELETE FROM subscribers WHERE chat_id = %s"
GET_ALL_SUBSCRIBERS_SQL = "SELECT chat_id FROM subscribers"


async def create_table(conn) -> None:
    async with conn.cursor() as cur:
        await cur.execute(CREATE_SUBSCRIBERS_SQL)


async def add_subscriber(conn, chat_id: int) -> bool:
    async with conn.cursor() as cur:
        await cur.execute(ADD_SUBSCRIBER_SQL, (chat_id,))
        return cur.rowcount == 1


async def remove_subscriber(conn, chat_id: int) -> bool:
    async with conn.cursor() as cur:
        await cur.execute(REMOVE_SUBSCRIBER_SQL, (chat_id,))
        return cur.rowcount == 1


async def get_all_subscribers(conn) -> list[int]:
    async with conn.cursor() as cur:
        await cur.execute(GET_ALL_SUBSCRIBERS_SQL)
        rows = await cur.fetchall()
        return [row[0] for row in rows]
