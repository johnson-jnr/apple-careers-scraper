import html
import logging
from collections import Counter, defaultdict

from apple_careers.utils.location_map import resolve_location

logger = logging.getLogger(__name__)

APPLE_JOBS_URL = "https://jobs.apple.com/en-us/search"


def build_summary(
    items: list[dict], date: str, insight: str = ""
) -> tuple[str, list[str]]:
    dept_counts = Counter()
    country_totals = Counter()
    city_counts: dict[str, Counter] = defaultdict(Counter)
    unmapped: Counter = Counter()

    for item in items:
        dept_counts[item["department"]] += 1
        country, city = resolve_location(item["location"])
        if country is None:
            unmapped[item["location"]] += 1
        else:
            country_totals[country] += 1
            if city:
                city_counts[country][city] += 1

    if unmapped:
        logger.warning(
            "Unmapped locations found (update location_map.py): %s", list(unmapped)
        )

    lines = [
        f"<code>💼 Apple Jobs — {date}</code>",
        "",
        f"📊 {len(items)} jobs posted today",
    ]
    if insight:
        lines += ["", f"<blockquote>💡 {html.escape(insight)}</blockquote>"]
    lines += [
        "",
        "<b>🏢 By Department:</b>",
    ]
    for dept, count in dept_counts.most_common():
        lines.append(f"  • {html.escape(dept)} — {count}")

    count_to_countries: dict[int, list[str]] = defaultdict(list)
    for country, count in country_totals.most_common():
        if city_counts[country]:
            count_to_countries[count].insert(0, country)
        else:
            count_to_countries[count].append(country)

    lines += ["", "<b>🌍 By Location:</b>"]
    for count, countries in sorted(count_to_countries.items(), reverse=True):
        with_cities = [c for c in countries if city_counts[c]]
        without_cities = [c for c in countries if not city_counts[c]]

        for country in with_cities:
            lines.append(f"  • {html.escape(country)} — {count}")
            for city, city_count in city_counts[country].most_common():
                lines.append(f"      - {html.escape(city)}: {city_count}")

        if without_cities:
            lines.append(
                f"  • {', '.join(html.escape(c) for c in without_cities)} — {count}"
            )

    if unmapped:
        lines += ["", "<b>📍 Other Locations:</b>"]
        for location, count in unmapped.most_common():
            lines.append(f"  • {html.escape(location)} — {count}")

    lines += ["", f"🔗 View jobs: {APPLE_JOBS_URL}"]

    return "\n".join(lines), list(unmapped.keys())
