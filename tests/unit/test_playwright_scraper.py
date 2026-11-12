from unittest.mock import MagicMock, patch

from ingestion.web_scraper.playwright_scraper import scrape_article


def test_scrape_article_returns_conforming_news_payload():
    mock_playwright = MagicMock()
    mock_browser = MagicMock()
    mock_context = MagicMock()
    mock_page = MagicMock()

    mock_playwright.__enter__.return_value = mock_playwright
    mock_playwright.chromium.launch.return_value = mock_browser
    mock_browser.new_context.return_value = mock_context
    mock_context.new_page.return_value = mock_page

    mock_page.locator.return_value.first.text_content.return_value = "Sample Tech News"
    mock_page.locator.return_value.all_text_contents.return_value = ["First paragraph.", "Second paragraph."]
    mock_page.locator.return_value.first.count.return_value = 0

    with patch("ingestion.web_scraper.playwright_scraper.sync_playwright", return_value=mock_playwright):
        result = scrape_article("https://news.example.test/tech/update-1")

    assert result["title"] == "Sample Tech News"
    assert result["source"] == "news.example.test"
    assert "First paragraph. Second paragraph." in result["body"]
    assert result["event_id"] is not None
    assert result["content_hash"] is not None
    assert result["published_at"].endswith("Z")
