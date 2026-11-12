"""Playwright-based scraper for dynamic, client-side rendered financial news pages."""

from __future__ import annotations

import logging
from datetime import datetime
from urllib.parse import urlsplit

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

from ingestion.common.ids import (
    make_content_hash,
    make_event_id,
    to_utc_iso,
    utc_now_iso,
)

logger = logging.getLogger(__name__)


def scrape_article(
    url: str,
    wait_selector: str | None = None,
    timeout_ms: int = 30000,
    headless: bool = True,
) -> dict[str, str | None]:
    """Scrape and normalize dynamic article content rendered with JavaScript.

    Returns a standardized dictionary conforming to the news.raw schema.
    """
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError(f"Invalid HTTP(S) URL: {url}")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        context = browser.new_context(
            user_agent="FinPulseRadar/1.0 (+https://github.com/SRMOHAMED01/Finpulse-radar)"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)

            # Wait for specific selector or common article containers if given
            if wait_selector:
                page.wait_for_selector(wait_selector, timeout=timeout_ms)
            else:
                for selector in ("article", "main", "h1"):
                    try:
                        page.wait_for_selector(selector, timeout=5000)
                        break
                    except PlaywrightTimeoutError:
                        continue

            title = (
                page.locator("h1").first.text_content()
                or page.locator("title").first.text_content()
                or ""
            ).strip()

            paragraphs = page.locator("article p, main p, p").all_text_contents()
            body = " ".join(p.strip() for p in paragraphs if p.strip())

            # Attempt to extract publication timestamp from meta or time tags
            published_at = None
            for meta_sel in (
                'meta[property="article:published_time"]',
                'meta[name="date"]',
                'meta[name="pubdate"]',
                "time[datetime]",
            ):
                tag = page.locator(meta_sel).first
                if tag.count() > 0:
                    published_at = tag.get_attribute("content") or tag.get_attribute("datetime")
                    if published_at:
                        break

            try:
                published_iso = (
                    to_utc_iso(datetime.fromisoformat(published_at))
                    if published_at
                    else utc_now_iso()
                )
            except (ValueError, TypeError):
                published_iso = utc_now_iso()

            event_id = make_event_id(url)
            content_hash = make_content_hash(title, body)

            return {
                "event_id": event_id,
                "source": parsed.hostname,
                "url": url,
                "title": title,
                "body": body or None,
                "published_at": published_iso,
                "collected_at": utc_now_iso(),
                "content_hash": content_hash,
                "language": "en",
            }
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Scrape a dynamic news page using Playwright")
    parser.add_argument("url", help="Target article URL")
    args = parser.parse_args()
    print(json.dumps(scrape_article(args.url), indent=2))
