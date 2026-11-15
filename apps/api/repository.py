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


def get_prices(ticker: str, start: str | None = None, end: str | None = None) -> list[dict[str, Any]]:
    """Return market candles for a ticker from the configured read backend."""
    if read_backend() == "postgres":
        try:
            from apps.api.db import fetch_market_prices

            return fetch_market_prices(ticker, start=start, end=end)
        except Exception as exc:
            logger.warning("PostgreSQL price read failed, falling back to JSONL: %s", exc)
    candles = [row for row in read_table("silver", "market_prices.jsonl") if row.get("ticker", "").upper() == ticker.upper()]
    if start:
        candles = [row for row in candles if str(row.get("ts", "")) >= start]
    if end:
        candles = [row for row in candles if str(row.get("ts", "")) <= end]
    candles.sort(key=lambda row: row.get("ts", ""))
    return candles


def table_stats() -> dict[str, Any]:
    """Return basic counts and availability for serving tables."""
    news = read_table("silver", "news.jsonl")
    prices = read_table("silver", "market_prices.jsonl")
    gold = read_table("gold", "news_market_correlation.jsonl")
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
            # Keep local news count as authoritative until news is synced to DB.
            tables["silver_market"] = db_counts.get("silver_market", tables["silver_market"])
            tables["gold_correlations"] = db_counts.get("gold_correlations", tables["gold_correlations"])
        except Exception as exc:
            logger.warning("PostgreSQL stats read failed, using JSONL counts: %s", exc)
            backend = "jsonl"
    return {
        "read_backend": backend,
        "lakehouse_path": str(lakehouse_root()),
        "tables": tables,
        "tickers": tickers,
        "warning": "Temporal association is not evidence of causation.",
    }