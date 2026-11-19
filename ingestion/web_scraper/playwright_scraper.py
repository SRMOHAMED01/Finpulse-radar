"""Playwright-based scraper for dynamic, client-side rendered financial news pages."""

from __future__ import annotations

import argparse
import json
import logging
from datetime import datetime
from urllib.parse import urlsplit

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from ingestion.common.ids import (
    make_content_hash,
    make_event_id,
    to_utc_iso,
    utc_now_iso,
)
from ingestion.common.retry import retry

logger = logging.getLogger(__name__)


def _normalize_body(paragraphs: list[str], max_chars: int = 8000) -> str | None:
    cleaned = [p.strip() for p in paragraphs if p and p.strip()]
    if not cleaned:
        return None
    text = " ".join(cleaned)
    return text[:max_chars].strip() or None


@retry(max_attempts=2, base_delay=1.0)
def _load_page(page, url: str, wait_selector: str | None, timeout_ms: int) -> None:
    page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
    if wait_selector:
        page.wait_for_selector(wait_selector, timeout=timeout_ms)
        return
    for selector in ("article", "main", "h1"):
        try:
            page.wait_for_selector(selector, timeout=min(5000, timeout_ms))
            return
        except PlaywrightTimeoutError:
            continue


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
            _load_page(page, url, wait_selector=wait_selector, timeout_ms=timeout_ms)

            title = (
                page.locator("h1").first.text_content()
                or page.locator("meta[property='og:title']").first.get_attribute("content")
                or page.locator("title").first.text_content()
                or ""
            ).strip()

            paragraphs = page.locator("article p, main p, [role='main'] p, p").all_text_contents()
            body = _normalize_body(paragraphs)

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

            content_hash = make_content_hash(title, body or "")
            return {
                "event_id": make_event_id(url),
                "source": parsed.hostname,
                "url": url,
                "title": title or parsed.hostname,
                "body": body,
                "published_at": published_iso,
                "collected_at": utc_now_iso(),
                "content_hash": content_hash,
                "language": "en",
            }
        finally:
            context.close()
            browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape a dynamic news page using Playwright")
    parser.add_argument("url", help="Target article URL")
    parser.add_argument("--wait-selector", default=None)
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--headed", action="store_true", help="Run browser in headed mode")
    args = parser.parse_args()
    print(json.dumps(scrape_article(args.url, wait_selector=args.wait_selector, timeout_ms=args.timeout_ms, headless=not args.headed), indent=2))


if __name__ == "__main__":
    main()
