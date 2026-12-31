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
        "entities": [{"ticker": "AAPL"}, {"type": "currency", "value": "100"}],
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
    assert stats.json()["event_tickers"] == ["AAPL"]
    assert dashboard.status_code == 200
    assert "Latest market events" in dashboard.text
    assert client.get("/dashboard/assets/dashboard.js").status_code == 200
    assert client.get("/dashboard/assets/dashboard.css").status_code == 200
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


def test_event_filters_apply_before_pagination(tmp_path, monkeypatch):
    monkeypatch.setenv("LAKEHOUSE_PATH", str(tmp_path))
    common = {"entities": [{"ticker": "AAPL"}], "sentiment": {"label": "positive"}, "body": "Profit grew"}
    rows = [
        {**common, "event_id": "old", "published_at": "2026-10-29T13:00:00Z"},
        {**common, "event_id": "new", "published_at": "2026-10-29T14:00:00Z"},
        {**common, "event_id": "other", "published_at": "2026-10-29T15:00:00Z", "sentiment": {"label": "negative"}},
    ]
    _write_jsonl(tmp_path / "silver/news.jsonl", rows)

    client = TestClient(app)
    result = client.get("/events", params={"q": "PROFIT", "ticker": "aapl", "sentiment": "positive", "limit": 1, "offset": 1})
    assert result.status_code == 200
    assert result.json()["total"] == 2
    assert [item["event_id"] for item in result.json()["items"]] == ["old"]


def test_price_range_compares_time_instants(tmp_path, monkeypatch):
    monkeypatch.setenv("LAKEHOUSE_PATH", str(tmp_path))
    _write_jsonl(tmp_path / "silver/market_prices.jsonl", [
        {"ticker": "AAPL", "ts": "2026-10-29T14:00:00Z"},
        {"ticker": "AAPL", "ts": "2026-10-29T16:05:00+02:00"},
        {"ticker": "AAPL", "ts": "2026-10-29T13:10:00-01:00"},
    ])

    response = TestClient(app).get("/prices/AAPL", params={
        "start": "2026-10-29T09:00:00-05:00", "end": "2026-10-29T14:05:00Z",
    })
    assert response.status_code == 200
    assert [row["ts"] for row in response.json()["candles"]] == [
        "2026-10-29T14:00:00Z", "2026-10-29T16:05:00+02:00",
    ]
