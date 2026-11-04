import scrapy
from datetime import datetime, timezone
from finpulse_news.items import NewsItem
from ingestion.common.ids import make_event_id, make_content_hash, utc_now_iso


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains = ["example.com"]
    start_urls = ["https://example.com"]

    def parse(self, response):
        for href in response.css("a::attr(href)").getall():
            yield response.follow(href, self.parse_article)

    def parse_article(self, response):
        title = response.css("h1::text").get() or response.css("title::text").get() or ""
        body = " ".join(response.css("p::text").getall()).strip()
        url = response.url
        item = NewsItem()
        item["title"] = title.strip()
        item["body"] = body
        item["url"] = url
        item["source"] = "example.com"
        item["published_at"] = utc_now_iso()
        item["collected_at"] = utc_now_iso()
        item["event_id"] = make_event_id(url)
        item["content_hash"] = make_content_hash(item["title"], body)
        item["language"] = "en"
        item["raw_html"] = response.text
        yield item
