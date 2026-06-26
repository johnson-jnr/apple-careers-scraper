# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class JobItem(scrapy.Item):
    title = scrapy.Field()
    department = scrapy.Field()
    location = scrapy.Field()
    date = scrapy.Field()
    url = scrapy.Field()
    description = scrapy.Field()
