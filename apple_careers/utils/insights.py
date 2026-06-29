import logging

from openai import AsyncOpenAI

from apple_careers.utils.location_map import resolve_location

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

_MODEL = "gpt-4o-mini"
_MAX_TOKENS = 80


_SYSTEM_PROMPT = (
    "You are a data analyst reviewing daily job posting data. "
    "Your job is to surface factual, observable patterns — not opinions or predictions. "
    "Stick strictly to what the data shows. Do not invent trends that are not visible in the numbers."
)


def _build_prompt(job_lines: list[str], total: int, date: str) -> str:
    jobs_text = "\n".join(f"  {line}" for line in job_lines)

    return (
        f"Apple posted {total} jobs on {date}.\n\n"
        f"Jobs (title | location):\n{jobs_text}\n\n"
        "In one sentence, identify the single most surprising or non-obvious pattern in this data. "
        "Look for: an unusual geographic concentration, a department spike hinting at a product push, or a role cluster signalling a strategic shift. "
        "If no strong pattern exists, state the most notable observable fact instead — e.g. the dominant location or most common role. "
        "Bad: 'Apple is expanding globally with diverse roles.' "
        "Good: 'Saudi Arabia leads all hiring today, almost entirely in operations — a rare signal of Gulf retail or logistics buildout.' "
        "Be specific. Name countries, roles, or departments. No generalities. Do not speculate beyond what the data shows."
    )


async def get_insight(api_key: str, items: list[dict], date: str) -> str:
    job_lines = []
    for item in items:
        country, city = resolve_location(item["location"])
        location_label = city or country or item["location"]
        job_lines.append(f"{item['title']} | {location_label}")

    try:
        client = AsyncOpenAI(api_key=api_key)
        response = await client.chat.completions.create(
            model=_MODEL,
            max_tokens=_MAX_TOKENS,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_prompt(job_lines, len(items), date)},
            ],
        )
        insight = response.choices[0].message.content.strip()
        logger.info("AI insight generated successfully.")
        return insight
    except Exception:
        logger.exception("Failed to generate AI insight, skipping.")
        return ""
