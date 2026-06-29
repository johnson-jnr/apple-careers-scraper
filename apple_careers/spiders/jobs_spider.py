import logging
from datetime import datetime
import scrapy
from scrapy_playwright.page import PageMethod
from apple_careers.items import JobItem

logger = logging.getLogger(__name__)


class JobsSpider(scrapy.Spider):
    name = "jobs_apple"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    custom_settings = {
        # "FEEDS": {f"output/json/jobs_{timestamp}.json": {"format": "json"}},
        "COOKIES_ENABLED": False,
        "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": 90000,  # 90 seconds
    }

    async def start(self):
        now = datetime.now()
        self.today = f"{now.strftime('%b')} {now.day}, {now.year}"
        self.page = 1
        yield self._search_request()

    def parse(self, response):
        jobs = response.css("#search-job-list li[data-core-accordion-item]")

        for job in jobs:
            date = job.css("span.job-posted-date::text").get("").strip()
            if date != self.today:
                break
            url = job.css("h3 a.link-inline::attr(href)").get()
            if url:
                yield response.follow(
                    url,
                    callback=self.parse_job,
                    errback=self.errback_job,
                    meta={
                        "playwright": True,
                        "playwright_page_methods": [
                            PageMethod("wait_for_selector", "#jobdetails-wrapper"),
                        ],
                        "playwright_page_goto_kwargs": {"wait_until": "domcontentloaded"},
                    },
                    cb_kwargs={
                        "title": job.css("h3 a.link-inline::text").get("").strip(),
                        "department": job.css("span.team-name::text").get("").strip(),
                        "location": job.css(
                            "div.job-title-location span:not(.a11y)::text"
                        )
                        .get("")
                        .strip(),
                        "date": date,
                        "url": response.urljoin(url),
                    },
                )
        else:
            self.page += 1
            yield self._search_request()

    def _search_request(self):
        return scrapy.Request(
            url=f"https://jobs.apple.com/en-us/search?page={self.page}",
            callback=self.parse,
            meta={
                "playwright": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_selector", "#search-job-list"),
                ],
            },
        )

    def errback_job(self, failure):
        logger.error(
            "Skipping job page due to %s: %s",
            failure.type.__name__,
            failure.request.url,
        )

    def parse_job(self, response, title, department, location, date, url):
        raw = response.css("#jobdetails-jobdescription span::text").get("").strip()
        first_sentence = raw.split("\n")[0].strip()
        yield JobItem(
            title=title,
            department=department,
            location=location,
            date=date,
            url=url,
            description=first_sentence,
        )
