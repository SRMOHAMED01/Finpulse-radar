import pytest
from jsonschema import ValidationError

from ingestion.common.ids import make_event_id, make_content_hash, utc_now_iso
from streaming.schemas import load_schema, validate_payload


def test_event_id_stable():
    a = make_event_id("https://example.com/article?utm_source=x")
    b = make_event_id("https://example.com/article")
    assert a == b


def test_content_hash_changes():
    h1 = make_content_hash("title", "body")
    h2 = make_content_hash("title", "body2")
    assert h1 != h2


def test_utc_now_iso():
    assert utc_now_iso().endswith("Z")


def test_schema_loader_loads_known_contracts():
    news_schema = load_schema("news.raw")
    market_schema = load_schema("market.raw")

    assert news_schema["title"] == "news.raw"
    assert market_schema["title"] == "market.raw"


def test_validate_payload_accepts_valid_news_and_market_records():
    valid_news = {
        "event_id": "evt-123",
        "source": "demo",
        "url": "https://example.test/article",
        "title": "Apple beats estimates",
        "body": "This is a sample article.",
        "published_at": "2026-10-29T08:30:00Z",
        "collected_at": "2026-10-29T08:31:12Z",
        "content_hash": "abc123",
    }
    valid_market = {
        "ticker": "AAPL",
        "ts": "2026-10-29T08:30:00Z",
        "open": 100.0,
        "high": 101.5,
        "low": 99.5,
        "close": 100.75,
        "volume": 1200000,
        "source": "demo",
    }

    validate_payload(valid_news, "news.raw")
    validate_payload(valid_market, "market.raw")


def test_validate_payload_rejects_invalid_record():
    invalid_news = {
        "event_id": "evt-456",
        "source": "demo",
        "url": "https://example.test/article",
        "title": "",
        "published_at": "2026-10-29T08:30:00Z",
        "collected_at": "2026-10-29T08:31:12Z",
        "content_hash": "abc456",
    }

    with pytest.raises(ValidationError):
        validate_payload(invalid_news, "news.raw")


@pytest.mark.parametrize("timestamp", ["not-a-date", "2026-10-29T08:30:00", "2026-10-29T10:30:00+02:00"])
def test_validate_payload_rejects_noncanonical_utc_timestamps(timestamp):
    record = {
        "event_id": "evt-utc",
        "source": "demo",
        "url": "https://example.test/article",
        "title": "Example",
        "published_at": timestamp,
        "collected_at": "2026-10-29T08:31:12Z",
        "content_hash": "abc123",
    }

    with pytest.raises(ValidationError):
        validate_payload(record, "news.raw")


def test_event_producer_routes_unknown_topic_to_dlq():
    from streaming.producers.kafka_producer import EventProducer

    producer = EventProducer.__new__(EventProducer)
    producer.producer = type("DummyProducer", (), {"produce": lambda self, *args, **kwargs: None})()
    producer.send_to_dlq = lambda *args, **kwargs: {"original_topic": args[0], "reason": args[2]}

    result = producer.send("bad.topic", "AAPL", {"not": "valid"})

    assert result is False
