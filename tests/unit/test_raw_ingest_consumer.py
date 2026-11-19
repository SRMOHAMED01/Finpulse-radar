import hashlib
import json

import pytest

from streaming.consumers.raw_ingest_consumer import (
    ingest_record,
    save_market_raw,
    save_news_raw,
)
from streaming.schemas import ValidationError


def sample_news(event_id="evt1"):
    return {
        "event_id": event_id,
        "source": "test-source",
        "url": "https://example.com/a",
        "title": "Apple posts record revenue",
        "body": "Body",
        "published_at": "2026-10-29T08:30:00Z",
        "collected_at": "2026-10-29T08:31:12Z",
        "content_hash": "hash1",
        "language": "en",
    }


def sample_market():
    return {
        "ticker": "AAPL",
        "ts": "2026-10-29T08:30:00Z",
        "open": 100.0,
        "high": 101.0,
        "low": 99.5,
        "close": 100.5,
        "volume": 1000,
        "currency": "USD",
        "source": "test-source",
    }


def test_save_news_raw_writes_stable_path(tmp_path):
    record = sample_news("abc123")
    path = save_news_raw(record, tmp_path)
    assert path.exists()
    assert path == tmp_path / "raw" / "news" / "2026-10-29" / "abc123.json"
    assert json.loads(path.read_text(encoding="utf-8"))["event_id"] == "abc123"


def test_save_market_raw_writes_deterministic_path(tmp_path):
    record = sample_market()
    path = save_market_raw(record, tmp_path)
    key = f"{record['ticker']}|{record['ts']}|{record['source']}"
    expected = hashlib.sha256(key.encode("utf-8")).hexdigest() + ".json"
    assert path.exists()
    assert path == tmp_path / "raw" / "market" / "2026-10-29" / expected
    assert json.loads(path.read_text(encoding="utf-8"))["ticker"] == "AAPL"


def test_ingest_record_dispatches_and_rejects_dlq_topic(tmp_path):
    news_path = ingest_record("news.raw", sample_news("n1"), tmp_path)
    market_path = ingest_record("market.raw", sample_market(), tmp_path)
    assert news_path.exists()
    assert market_path.exists()
    with pytest.raises(ValueError):
        ingest_record("processing.dlq", {"x": 1}, tmp_path)


def test_ingest_record_rejects_invalid_payload(tmp_path):
    bad = sample_news("n2")
    bad["published_at"] = "not-a-date"
    with pytest.raises(ValidationError):
        ingest_record("news.raw", bad, tmp_path)
