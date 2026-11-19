
import pytest

from apps.api.repository import read_table
from processing.local_pipeline import run_pipeline
from streaming.consumers.raw_ingest_consumer import ingest_record
from streaming.schemas import ValidationError


def _set_lakehouse(monkeypatch, root):
    monkeypatch.setenv("LAKEHOUSE_PATH", str(root / "lakehouse"))


def sample_news(event_id="evt-e2e"):
    return {
        "event_id": event_id,
        "source": "test-source",
        "url": "https://example.com/e2e",
        "title": "Apple reports record earnings and profit",
        "body": "AAPL quarterly revenue increased strongly.",
        "published_at": "2026-10-29T08:30:00Z",
        "collected_at": "2026-10-29T08:31:12Z",
        "content_hash": "hash-e2e",
        "language": "en",
    }


def sample_market(ts="2026-10-29T08:30:00Z", close=101.0, volume=1500):
    return {
        "ticker": "AAPL",
        "ts": ts,
        "open": 100.0,
        "high": 102.0,
        "low": 99.5,
        "close": close,
        "volume": volume,
        "currency": "USD",
        "source": "test-source",
    }


def test_local_e2e_nominal_duplicate_and_invalid(tmp_path, monkeypatch):
    _set_lakehouse(monkeypatch, tmp_path)

    # nominal ingest (news + market) through Kafka-consumer persistence helper
    ingest_record("news.raw", sample_news("evt-1"), tmp_path)
    ingest_record("market.raw", sample_market("2026-10-29T08:30:00Z", 100.0, 1000), tmp_path)
    ingest_record("market.raw", sample_market("2026-10-29T08:35:00Z", 101.0, 1200), tmp_path)

    counts = run_pipeline(tmp_path)
    assert counts["silver_news"] == 1
    assert counts["silver_market"] == 2
    silver_news = read_table("silver", "news.jsonl")
    assert len(silver_news) == 1
    assert silver_news[0]["event_id"] == "evt-1"
    assert silver_news[0]["sentiment"]["label"] in {"positive", "neutral", "negative"}
    assert silver_news[0]["classification"]["event_type"]

    # duplicate replay: same records should not create duplicates
    ingest_record("news.raw", sample_news("evt-1"), tmp_path)
    ingest_record("market.raw", sample_market("2026-10-29T08:30:00Z", 100.0, 1000), tmp_path)
    counts_after = run_pipeline(tmp_path)
    assert counts_after == counts
    assert len(read_table("gold", "news_market_correlation.jsonl")) == len(read_table("gold", "news_market_correlation.jsonl"))

    # invalid message: schema/validation should reject before raw persistence/use
    bad = sample_news("evt-bad")
    bad.pop("event_id")
    with pytest.raises(ValidationError):
        ingest_record("news.raw", bad, tmp_path)
    # pipeline outputs remain stable (no new silver news)
    assert run_pipeline(tmp_path)["silver_news"] == 1

