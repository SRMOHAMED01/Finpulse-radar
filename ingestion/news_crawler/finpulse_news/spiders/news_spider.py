from datetime import datetime
from typing import ClassVar
from urllib.parse import urlsplit

import scrapy
from finpulse_news.items import NewsItem

from ingestion.common.ids import (
    make_content_hash,
    make_event_id,
    to_utc_iso,
    utc_now_iso,
)


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains: ClassVar[list[str]] = []
    start_urls: ClassVar[list[str]] = []

    def __init__(self, *args, start_url=None, **kwargs):
        super().__init__(*args, **kwargs)
        if not start_url:
            raise ValueError("Pass start_url for a source you are authorized to crawl")
        parsed_url = urlsplit(start_url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname:
            raise ValueError("start_url must be an absolute HTTP(S) URL")
        self.allowed_domains = [parsed_url.hostname]
        self.start_urls = [start_url]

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
        item["source"] = urlsplit(response.url).hostname or "unknown"
        published_at = (
            response.css('meta[property="article:published_time"]::attr(content)').get()
            or response.css('meta[name="date"]::attr(content)').get()
            or response.css('time::attr(datetime)').get()
        )
        try:
            item["published_at"] = to_utc_iso(datetime.fromisoformat(published_at)) if published_at else utc_now_iso()
        except ValueError:
            item["published_at"] = utc_now_iso()
        item["collected_at"] = utc_now_iso()
        item["event_id"] = make_event_id(url)
        item["content_hash"] = make_content_hash(item["title"], body)
        item["language"] = "en"
        item["raw_html"] = response.text
        yield item
