from pathlib import Path

import scrapy


class QuotesSpider(scrapy.Spider):
    name = "jobs_apple"

    async def start(self):
        urls = ["https://jobs.apple.com/en-ng/search?page=1"]
        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        filename = f"jobs-apple.html"
        Path(filename).write_bytes(response.body)
        self.log(f"Saved file {filename}")
