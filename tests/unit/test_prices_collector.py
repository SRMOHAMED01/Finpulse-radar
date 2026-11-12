from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from ingestion.market_collectors.prices_collector import (
    PricesCollector,
    publish_to_kafka,
    save_raw,
)


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        timestamp = int(datetime(2026, 10, 29, 14, tzinfo=UTC).timestamp())
        return {
            "chart": {
                "error": None,
                "result": [{
                    "timestamp": [timestamp],
                    "indicators": {"quote": [{
                        "open": [100.0], "high": [102.0], "low": [99.0],
                        "close": [101.0], "volume": [1200],
                    }]},
                    "meta": {"currency": "USD"},
                }],
            }
        }


def test_market_collector_normalizes_and_saves_idempotently(tmp_path, monkeypatch):
    monkeypatch.setattr("ingestion.market_collectors.prices_collector.requests.get", lambda *args, **kwargs: FakeResponse())

    rows = PricesCollector().fetch(["aapl"], "2026-10-29T00:00:00Z", "2026-10-30T00:00:00Z")
    first_count = save_raw(rows, tmp_path)
    first_files = list((tmp_path / "raw" / "market").rglob("*.json"))
    second_count = save_raw(rows, tmp_path)

    assert first_count == second_count == 1
    assert len(first_files) == 1
    assert rows[0]["ticker"] == "AAPL"
    assert rows[0]["ts"] == "2026-10-29T14:00:00Z"
    assert rows[0]["currency"] == "USD"


def test_publish_to_kafka():
    candles = [{
        "ticker": "AAPL",
        "ts": "2026-10-29T14:00:00Z",
        "open": 100.0,
        "high": 102.0,
        "low": 99.0,
        "close": 101.0,
        "volume": 1200,
        "source": "yahoo_chart",
    }]
    mock_producer = MagicMock()
    mock_producer.send.return_value = True

    with patch("streaming.producers.kafka_producer.EventProducer", return_value=mock_producer):
        count = publish_to_kafka(candles, bootstrap="localhost:9092")

    assert count == 1
    mock_producer.send.assert_called_once_with(topic="market.raw", key="AAPL", payload=candles[0])
    mock_producer.close.assert_called_once()
