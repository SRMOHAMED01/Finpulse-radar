"""Read-only access to serving tables (local JSONL by default, optional PostgreSQL)."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def lakehouse_root() -> Path:
    return Path(os.getenv("LAKEHOUSE_PATH", "data/lakehouse"))


def read_backend() -> str:
    backend = os.getenv("API_READ_BACKEND", "jsonl").strip().lower()
    return backend if backend in {"jsonl", "postgres"} else "jsonl"


def read_table(layer: str, table: str) -> list[dict[str, Any]]:
    path = lakehouse_root() / layer / table
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise TypeError(f"Expected a JSON object at {path}:{line_number}")
            records.append(value)
    return records


def _jsonl_prices(ticker: str, start: str | None = None, end: str | None = None) -> list[dict[str, Any]]:
    candles = [row for row in read_table("silver", "market_prices.jsonl") if row.get("ticker", "").upper() == ticker.upper()]
    if start:
        candles = [row for row in candles if str(row.get("ts", "")) >= start]
    if end:
        candles = [row for row in candles if str(row.get("ts", "")) <= end]
    candles.sort(key=lambda row: row.get("ts", ""))
    return candles


def get_prices(ticker: str, start: str | None = None, end: str | None = None) -> list[dict[str, Any]]:
    """Return market candles for a ticker from the configured read backend."""
    if read_backend() == "postgres":
        try:
            from apps.api.db import fetch_market_prices

            return fetch_market_prices(ticker, start=start, end=end)
        except (RuntimeError, OSError, ImportError) as exc:
            logger.warning("PostgreSQL price read failed, falling back to JSONL: %s", exc)
    return _jsonl_prices(ticker, start=start, end=end)

def ingest_price(record: dict[str, Any]) -> None:
    """Append or replace one market candle in JSONL or PostgreSQL."""
    if read_backend() == "postgres":
        try:
            from apps.api.db import upsert_market_prices

            upsert_market_prices([record])
            return
        except (RuntimeError, OSError, ImportError) as exc:
            logger.warning("PostgreSQL price ingest failed, falling back to JSONL: %s", exc)

    path = lakehouse_root() / "silver" / "market_prices.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    key = (
        str(record["ticker"]).upper(),
        str(record["ts"]),
        str(record.get("source", "synthetic-demo")),
    )
    rows = read_table("silver", "market_prices.jsonl")
    rows = [row for row in rows if (
        str(row.get("ticker", "")).upper(),
        str(row.get("ts", "")),
        str(row.get("source", "synthetic-demo")),
    ) != key]
    rows.append(record)
    rows.sort(key=lambda row: (str(row.get("ticker", "")), str(row.get("ts", "")), str(row.get("source", ""))))
    path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8")


def _jsonl_correlations(event_id: str | None = None) -> list[dict[str, Any]]:
    rows = read_table("gold", "news_market_correlation.jsonl")
    if event_id:
        rows = [row for row in rows if row.get("event_id") == event_id]
    return rows


def get_correlations(event_id: str | None = None) -> list[dict[str, Any]]:
    if read_backend() == "postgres":
        try:
            from apps.api.db import fetch_gold_correlations

            return fetch_gold_correlations(event_id=event_id)
        except (RuntimeError, OSError, ImportError) as exc:
            logger.warning("PostgreSQL correlation read failed, falling back to JSONL: %s", exc)
    return _jsonl_correlations(event_id=event_id)


def _jsonl_news(event_id: str | None = None) -> list[dict[str, Any]]:
    rows = read_table("silver", "news.jsonl")
    if event_id:
        rows = [row for row in rows if row.get("event_id") == event_id]
    rows.sort(key=lambda item: item.get("published_at", ""), reverse=True)
    return rows


def get_news(event_id: str | None = None) -> list[dict[str, Any]]:
    if read_backend() == "postgres":
        try:
            from apps.api.db import fetch_silver_news

            return fetch_silver_news(event_id=event_id)
        except (RuntimeError, OSError, ImportError) as exc:
            logger.warning("PostgreSQL news read failed, falling back to JSONL: %s", exc)
    return _jsonl_news(event_id=event_id)


def get_event(event_id: str) -> dict[str, Any] | None:
    rows = get_news(event_id=event_id)
    return rows[0] if rows else None


def search_news(q: str, ticker: str | None = None, limit: int = 10) -> list[dict[str, Any]]:
    query = q.strip().casefold()
    if not query:
        return []
    articles = get_news()
    if ticker:
        wanted = ticker.upper()
        articles = [a for a in articles if wanted in {e["ticker"] for e in a.get("entities", [])}]
    hits = [
        article for article in articles
        if query in f"{article.get('title', '')} {article.get('body', '')}".casefold()
    ]
    hits.sort(key=lambda item: item.get("published_at", ""), reverse=True)
    return hits[:limit]


def table_stats() -> dict[str, Any]:
    """Return basic counts and availability for serving tables."""
    news = get_news()
    prices = _jsonl_prices_for_stats()
    gold = get_correlations()
    tickers = sorted({row.get("ticker") for row in prices if row.get("ticker")})
    tables = {
        "silver_news": len(news),
        "silver_market": len(prices),
        "gold_correlations": len(gold),
    }
    backend = read_backend()
    if backend == "postgres":
        try:
            from apps.api.db import fetch_serving_counts

            db_counts = fetch_serving_counts()
            for key in ("silver_news", "silver_market", "gold_correlations"):
                if key in db_counts:
                    tables[key] = db_counts[key]
        except (RuntimeError, OSError, ImportError) as exc:
            logger.warning("PostgreSQL stats read failed, using available counts: %s", exc)
            backend = "jsonl"
    return {
        "read_backend": backend,
        "lakehouse_path": str(lakehouse_root()),
        "tables": tables,
        "tickers": tickers,
        "warning": "Temporal association is not evidence of causation.",
    }


def _jsonl_prices_for_stats() -> list[dict[str, Any]]:
    return read_table("silver", "market_prices.jsonl")