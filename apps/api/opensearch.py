"""Optional OpenSearch integration scaffold for indexing and searching news documents."""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

try:
    from opensearchpy import OpenSearch

    OPENSEARCH_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency/runtime
    OpenSearch = None  # type: ignore
    OPENSEARCH_AVAILABLE = False


def get_opensearch_url() -> str:
    return os.getenv("OPENSEARCH_URL", "http://localhost:9200")


def get_news_index() -> str:
    return os.getenv("OPENSEARCH_NEWS_INDEX", "finpulse-news")


def get_client():
    """Return an OpenSearch client or raise a clear runtime error."""
    if not OPENSEARCH_AVAILABLE:
        raise RuntimeError("opensearch-py is not installed")
    return OpenSearch(
        hosts=[get_opensearch_url()],
        http_compress=True,
        use_ssl=get_opensearch_url().startswith("https://"),
        verify_certs=os.getenv("OPENSEARCH_VERIFY_CERTS", "false").lower() in {"1", "true", "yes"},
        ssl_assert_hostname=False,
        ssl_show_warn=False,
    )


def ensure_news_index(client=None) -> str:
    client = client or get_client()
    index = get_news_index()
    if client.indices.exists(index=index):
        return index
    body = {
        "settings": {"index": {"number_of_shards": 1, "number_of_replicas": 0}},
        "mappings": {
            "properties": {
                "event_id": {"type": "keyword"},
                "source": {"type": "keyword"},
                "url": {"type": "keyword"},
                "title": {"type": "text"},
                "body": {"type": "text"},
                "published_at": {"type": "date"},
                "collected_at": {"type": "date"},
                "language": {"type": "keyword"},
                "tickers": {"type": "keyword"},
                "sentiment_label": {"type": "keyword"},
                "event_type": {"type": "keyword"},
            }
        },
    }
    client.indices.create(index=index, body=body)
    return index


def to_news_document(article: dict[str, Any]) -> dict[str, Any]:
    entities = article.get("entities") or []
    sentiment = article.get("sentiment") or {}
    classification = article.get("classification") or {}
    tickers = [e.get("ticker") for e in entities if isinstance(e, dict) and e.get("ticker")]
    return {
        "event_id": article.get("event_id"),
        "source": article.get("source"),
        "url": article.get("url"),
        "title": article.get("title"),
        "body": article.get("body"),
        "published_at": article.get("published_at"),
        "collected_at": article.get("collected_at"),
        "language": article.get("language"),
        "tickers": tickers,
        "sentiment_label": sentiment.get("label"),
        "event_type": classification.get("event_type"),
    }


def index_news_documents(articles: list[dict[str, Any]], client=None) -> int:
    client = client or get_client()
    index = ensure_news_index(client)
    indexed = 0
    for article in articles:
        doc = to_news_document(article)
        event_id = doc.get("event_id")
        if not event_id:
            continue
        client.index(index=index, id=event_id, body=doc, refresh=False)
        indexed += 1
    if indexed:
        client.indices.refresh(index=index)
    return indexed
