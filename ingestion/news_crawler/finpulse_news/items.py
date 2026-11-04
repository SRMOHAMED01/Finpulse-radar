import scrapy


class NewsItem(scrapy.Item):
    event_id = scrapy.Field()
    source = scrapy.Field()
    url = scrapy.Field()
    title = scrapy.Field()
    body = scrapy.Field()
    published_at = scrapy.Field()
    collected_at = scrapy.Field()
    content_hash = scrapy.Field()
    language = scrapy.Field()
    raw_html = scrapy.Field()
