from datetime import datetime
import scrapy
from scrapy.utils.response import open_in_browser
from scrapy_playwright.page import PageMethod


class JobsSpider(scrapy.Spider):
    name = "jobs_apple"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    custom_settings = {
        "FEEDS": {f"output/json/jobs_{timestamp}.json": {"format": "json"}}
    }

    async def start(self):
        urls = ["https://jobs.apple.com/en-ng/search?page=1"]
        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        for job in response.css("#search-job-list li[data-core-accordion-item]"):
            url = job.css("h3 a.link-inline::attr(href)").get()
            yield response.follow(
                url,
                callback=self.parse_job,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_selector", "#jobdetails-wrapper"),
                    ],
                },
                cb_kwargs={
                    "title": job.css("h3 a.link-inline::text").get("").strip(),
                    "department": job.css("span.team-name::text").get("").strip(),
                    "location": job.css(
                        "span.table--advanced-search__location-sub::text"
                    )
                    .get("")
                    .strip(),
                },
            )
            return  # remove to parse all

    def parse_job(self, response, title, department, location):
        raw = response.css("#jobdetails-jobdescription span::text").get("").strip()
        first_sentence = raw.split("\n")[0].strip()
        yield {
            "title": title,
            "department": department,
            "location": location,
            "description": first_sentence,
        }
