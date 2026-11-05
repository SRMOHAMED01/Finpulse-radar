"""Generate labeled synthetic inputs for a repeatable local demonstration."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ingestion.common.ids import make_content_hash, make_event_id


def generate(data_root: str | Path = "data") -> tuple[int, int]:
    root = Path(data_root)
    news_dir = root / "raw" / "news" / "demo"
    market_dir = root / "raw" / "market" / "demo"
    news_dir.mkdir(parents=True, exist_ok=True)
    market_dir.mkdir(parents=True, exist_ok=True)

    samples = [
        ("AAPL", "Apple reports record profit and revenue growth", "Synthetic demo: Apple announces record quarterly profit."),
        ("MSFT", "Microsoft shares fall after reported loss", "Synthetic demo: Microsoft discusses a quarterly loss."),
    ]
    base = datetime(2026, 10, 29, 14, 0, tzinfo=UTC)
    news_records = []
    market_records = []
    for index, (ticker, title, body) in enumerate(samples):
        published = base + timedelta(days=index)
        url = f"https://demo.invalid/news/{ticker.lower()}-sample-{index + 1}"
        article = {
            "event_id": make_event_id(url),
            "source": "synthetic-demo",
            "url": url,
            "title": title,
            "body": body,
            "published_at": published.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "collected_at": (published + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "content_hash": make_content_hash(title, body),
            "language": "en",
        }
        news_records.append(article)
        news_path = news_dir / f"{article['event_id']}.json"
        news_path.write_text(json.dumps(article, indent=2), encoding="utf-8")

        opening = 220.0 if ticker == "AAPL" else 420.0
        movement = 2.2 if ticker == "AAPL" else -3.1
        for minutes in (0, 5, 60, 1440):
            price = opening + movement * (minutes / 1440)
            stamp = (published + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
            row = {
                "ticker": ticker,
                "ts": stamp,
                "open": round(price, 4),
                "high": round(price + 0.4, 4),
                "low": round(price - 0.4, 4),
                "close": round(price + movement / 20 if minutes else price, 4),
                "volume": 1_000_000 + minutes * 100,
                "currency": "USD",
                "source": "synthetic-demo",
            }
            market_records.append(row)
            market_path = market_dir / f"{ticker}_{stamp.replace(':', '').replace('-', '')}.json"
            market_path.write_text(json.dumps(row, indent=2), encoding="utf-8")
    return len(news_records), len(market_records)


if __name__ == "__main__":
    news_count, price_count = generate()
    print(f"Generated {news_count} synthetic news items and {price_count} synthetic candles under data/raw/.")