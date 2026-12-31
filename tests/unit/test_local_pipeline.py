import json

from ingestion.common.ids import make_content_hash, make_event_id
from processing.local_pipeline import run_pipeline


def _write(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record), encoding="utf-8")


def test_pipeline_enriches_and_replays_idempotently(tmp_path):
    published = "2026-10-29T14:00:00Z"
    url = "https://example.test/aapl-news"
    title = "Apple reports record profit growth"
    body = "Apple announced strong earnings of $1.2B, up 5%."
    article = {
        "event_id": make_event_id(url),
        "source": "test",
        "url": url,
        "title": title,
        "body": body,
        "published_at": published,
        "collected_at": "2026-10-29T14:01:00Z",
        "content_hash": make_content_hash(title, body),
    }
    _write(tmp_path / "raw/news/one.json", article)
    _write(tmp_path / "raw/news/duplicate.json", article)
    for index, (timestamp, close) in enumerate(((published, 100.0), ("2026-10-29T14:05:00Z", 101.0))):
        _write(tmp_path / f"raw/market/{index}.json", {
            "ticker": "AAPL", "ts": timestamp, "open": close, "high": close + 1,
            "low": close - 1, "close": close, "volume": 1000, "source": "test",
        })

    first_counts = run_pipeline(tmp_path)
    gold_path = tmp_path / "lakehouse/gold/news_market_correlation.jsonl"
    first_output = gold_path.read_text(encoding="utf-8")
    second_counts = run_pipeline(tmp_path)

    assert first_counts == {"bronze_news": 1, "silver_news": 1, "silver_market": 2, "gold_correlations": 1}
    assert second_counts == first_counts
    assert gold_path.read_text(encoding="utf-8") == first_output
    result = json.loads(first_output)
    enriched = json.loads((tmp_path / "lakehouse/silver/news.jsonl").read_text(encoding="utf-8"))
    assert {entity.get("type") for entity in enriched["entities"]} >= {"currency", "percentage"}
    assert result["ticker"] == "AAPL"
    assert result["returns"]["5m"] == 0.01
    assert result["returns"]["1h"] is None
    assert result["returns"]["1d"] is None
    assert result["sentiment"]["label"] == "positive"
    assert "volume_zscore" in result
    assert "volume_anomaly" in result
    assert "not evidence of causation" in result["warning"]


def test_pipeline_rejects_invalid_market_data(tmp_path):
    record = {
        "ticker": "AAPL", "ts": "2026-10-29T14:00:00Z", "open": 100,
        "high": 90, "low": 95, "close": 100, "volume": 1, "source": "test",
    }
    _write(tmp_path / "raw/market/invalid.json", record)

    try:
        run_pipeline(tmp_path)
    except ValueError as exc:
        assert "Invalid OHLCV" in str(exc)
    else:
        raise AssertionError("Invalid market record should be rejected")


def test_pipeline_rejects_non_utc_news_timestamp(tmp_path):
    article = {
        "event_id": "evt-invalid-time",
        "source": "test",
        "url": "https://example.test/article",
        "title": "Example article",
        "published_at": "2026-10-29T14:00:00",
        "collected_at": "2026-10-29T14:01:00Z",
        "content_hash": "abc123",
    }
    _write(tmp_path / "raw/news/article.json", article)

    try:
        run_pipeline(tmp_path)
    except ValueError as exc:
        assert "Invalid news record" in str(exc)
    else:
        raise AssertionError("A timestamp without a UTC timezone must be rejected")


def test_pipeline_rejects_invalid_market_timestamp(tmp_path):
    candle = {
        "ticker": "AAPL", "ts": "yesterday", "open": 100, "high": 101,
        "low": 99, "close": 100, "volume": 1, "source": "test",
    }
    _write(tmp_path / "raw/market/candle.json", candle)

    try:
        run_pipeline(tmp_path)
    except ValueError as exc:
        assert "Invalid market record" in str(exc)
    else:
        raise AssertionError("An invalid market timestamp must be rejected")
