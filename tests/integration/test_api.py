import json

from fastapi.testclient import TestClient

from apps.api import repository
from apps.api.main import app


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def test_serving_endpoints_read_pipeline_tables(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "lakehouse_root", lambda: tmp_path)
    article = {
        "event_id": "event-1",
        "title": "Apple reports record profit",
        "body": "Quarterly earnings grew.",
        "url": "https://example.test/article",
        "published_at": "2026-10-29T14:00:00Z",
        "entities": [{"ticker": "AAPL"}],
        "sentiment": {"label": "positive", "score": 0.4},
    }
    correlation = {"event_id": "event-1", "ticker": "AAPL", "score": 0.8}
    candle = {
        "ticker": "AAPL", "ts": "2026-10-29T14:00:00Z", "open": 100,
        "high": 102, "low": 99, "close": 101, "volume": 1000, "source": "test",
    }
    _write_jsonl(tmp_path / "silver/news.jsonl", [article])
    _write_jsonl(tmp_path / "silver/market_prices.jsonl", [candle])
    _write_jsonl(tmp_path / "gold/news_market_correlation.jsonl", [correlation])

    client = TestClient(app)
    events = client.get("/events", params={"ticker": "aapl", "sentiment": "positive"})
    search = client.get("/search", params={"q": "record profit", "ticker": "AAPL"})
    prices = client.get("/prices/aapl")
    health = client.get("/health")
    stats = client.get("/stats")
    dashboard = client.get("/dashboard")

    assert events.status_code == 200
    assert events.json()["total"] == 1
    assert events.json()["items"][0]["correlations"] == [correlation]
    assert search.json()["total"] == 1
    assert search.json()["hits"][0]["correlations"] == [correlation]
    assert len(prices.json()["candles"]) == 1
    assert health.status_code == 200
    assert health.json()["tables"]["silver_news"] == 1
    assert health.json()["tables"]["gold_correlations"] == 1
    assert stats.status_code == 200
    assert stats.json()["read_backend"] == "jsonl"
    assert "AAPL" in stats.json()["tickers"]
    assert dashboard.status_code == 200
    assert "Latest market events" in dashboard.text
    assert client.get("/events/missing").status_code == 404


def test_price_ingestion_deduplicates_and_validates(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "lakehouse_root", lambda: tmp_path)

    client = TestClient(app)
    payload = {
        "ticker": " aapl ",
        "ts": "2026-10-29T14:00:00Z",
        "open": 100,
        "high": 102,
        "low": 99,
        "close": 101,
        "volume": 1000,
        "source": "test",
    }

    first = client.post("/prices", json=payload)
    second = client.post("/prices", json=payload)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["record"]["ticker"] == "AAPL"

    rows = repository.read_table("silver", "market_prices.jsonl")
    assert len(rows) == 1
    assert rows[0]["ticker"] == "AAPL"

    invalid = dict(payload, high=98)
    response = client.post("/prices", json=invalid)
    assert response.status_code == 422