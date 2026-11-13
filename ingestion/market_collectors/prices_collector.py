import argparse
import hashlib
import json
import logging
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import requests

from ingestion.common.retry import retry
from ingestion.market_collectors.base_collector import BaseCollector

logger = logging.getLogger(__name__)


class PricesCollector(BaseCollector):
    """Fetch daily OHLCV candles from Yahoo's chart endpoint.

    Review the provider's current terms and rate limits before production use.
    """

    source = "yahoo_chart"
    endpoint = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"

    @retry(max_attempts=3, base_delay=1.0)
    def _fetch_ticker(self, ticker: str, start_epoch: int, end_epoch: int) -> dict:
        response = requests.get(
            self.endpoint.format(ticker=ticker),
            params={"period1": start_epoch, "period2": end_epoch, "interval": "1d", "events": "history"},
            headers={"User-Agent": "FinPulseRadar/0.1"},
            timeout=20,
        )
        response.raise_for_status()
        return response.json()

    def fetch(self, tickers, start, end):
        rows = []
        start_epoch = int(_as_utc(start).timestamp())
        end_epoch = int(_as_utc(end).timestamp())
        if start_epoch >= end_epoch:
            raise ValueError("start must be earlier than end")
        for ticker in tickers:
            ticker = ticker.upper()
            payload = self._fetch_ticker(ticker, start_epoch, end_epoch)
            chart = payload.get("chart", {})
            if chart.get("error"):
                raise RuntimeError(f"Market provider error for {ticker}: {chart['error']}")
            results = chart.get("result") or []
            if not results:
                logger.warning("No market data returned for %s", ticker)
                continue
            result = results[0]
            quote = result["indicators"]["quote"][0]
            currency = result.get("meta", {}).get("currency")
            for index, timestamp in enumerate(result.get("timestamp") or []):
                values = {name: quote.get(name, [])[index] for name in ("open", "high", "low", "close", "volume")}
                if any(value is None for value in values.values()):
                    continue
                row = self.normalize({
                    "ticker": ticker,
                    "ts": datetime.fromtimestamp(timestamp, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    **values,
                    "currency": currency,
                })
                self.validate(row)
                rows.append(row)
        logger.info("Fetched %s market candles for %s ticker(s)", len(rows), len(tickers))
        return rows


def _as_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed.astimezone(UTC)


def save_raw(rows, data_root: str | Path = "data") -> int:
    """Persist each candle as a stable raw JSON file; safe to rerun."""
    root = Path(data_root) / "raw" / "market"
    for row in rows:
        day = row["ts"][:10]
        folder = root / day
        folder.mkdir(parents=True, exist_ok=True)
        key = f"{row['ticker']}|{row['ts']}|{row['source']}"
        filename = hashlib.sha256(key.encode("utf-8")).hexdigest() + ".json"
        path = folder / filename
        path.write_text(json.dumps(row, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(rows)


def publish_to_kafka(rows, bootstrap: str = "localhost:9092") -> int:
    """Publish validated candles to Kafka topic market.raw with DLQ fallback."""
    from streaming.producers.kafka_producer import EventProducer

    producer = EventProducer(bootstrap=bootstrap)
    sent_count = 0
    for row in rows:
        success = producer.send(topic="market.raw", key=row["ticker"], payload=row)
        if success:
            sent_count += 1
    producer.close()
    return sent_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect daily market candles to data/raw/market")
    parser.add_argument("--tickers", nargs="+", default=["AAPL", "MSFT"])
    parser.add_argument("--start", default=(datetime.now(UTC) - timedelta(days=7)).strftime("%Y-%m-%dT00:00:00Z"))
    parser.add_argument("--end", default=datetime.now(UTC).strftime("%Y-%m-%dT00:00:00Z"))
    parser.add_argument("--data-root", default=os.getenv("DATA_ROOT", "data"))
    parser.add_argument("--publish-kafka", action="store_true", help="Publish candles to Kafka topic market.raw")
    parser.add_argument("--kafka-bootstrap", default=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"))
    args = parser.parse_args()

    candles = PricesCollector().fetch(args.tickers, args.start, args.end)
    saved = save_raw(candles, args.data_root)
    print(f"Saved {saved} market candles.")

    if args.publish_kafka:
        published = publish_to_kafka(candles, args.kafka_bootstrap)
        print(f"Published {published}/{len(candles)} candles to Kafka market.raw.")
