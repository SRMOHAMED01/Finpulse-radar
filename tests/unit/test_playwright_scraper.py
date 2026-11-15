from unittest.mock import MagicMock, patch

import pytest

from ingestion.web_scraper.playwright_scraper import _normalize_body, scrape_article


def test_normalize_body_trims_and_joins():
    assert _normalize_body(["  First.  ", "", "Second."]) == "First. Second."
    assert _normalize_body([]) is None


def test_scrape_article_rejects_invalid_url():
    with pytest.raises(ValueError):
        scrape_article("not-a-url")


def test_scrape_article_returns_conforming_news_payload():
    mock_playwright = MagicMock()
    mock_browser = MagicMock()
    mock_context = MagicMock()
    mock_page = MagicMock()

    mock_playwright.__enter__.return_value = mock_playwright
    mock_playwright.chromium.launch.return_value = mock_browser
    mock_browser.new_context.return_value = mock_context
    mock_context.new_page.return_value = mock_page

    def locator_side_effect(selector):
        loc = MagicMock()
        loc.first.count.return_value = 0
        loc.first.get_attribute.return_value = None
        if selector == "h1":
            loc.first.text_content.return_value = "Sample Tech News"
            loc.all_text_contents.return_value = []
        elif selector == "title":
            loc.first.text_content.return_value = "Fallback title"
            loc.all_text_contents.return_value = []
        elif "p" in selector:
            loc.first.text_content.return_value = None
            loc.all_text_contents.return_value = ["First paragraph.", "Second paragraph."]
        else:
            loc.first.text_content.return_value = None
            loc.all_text_contents.return_value = []
        return loc

    mock_page.locator.side_effect = locator_side_effect

    with patch("ingestion.web_scraper.playwright_scraper.sync_playwright", return_value=mock_playwright):
        result = scrape_article("https://news.example.test/tech/update-1")

    assert result["title"] == "Sample Tech News"
    assert result["source"] == "news.example.test"
    assert "First paragraph. Second paragraph." in result["body"]
    assert result["event_id"] is not None
    assert result["content_hash"] is not None
    assert result["published_at"].endswith("Z")
