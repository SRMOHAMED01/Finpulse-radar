"""Sync local Silver/Gold JSONL tables into PostgreSQL serving tables."""

from __future__ import annotations

import argparse
import json
import os

from apps.api.db import (
    init_db,
    upsert_gold_correlations,
    upsert_market_prices,
    upsert_silver_news,
)
from apps.api.repository import lakehouse_root, read_table


def sync_gold(data_root: str | None = None) -> int:
    if data_root:
        os.environ["LAKEHOUSE_PATH"] = os.path.join(data_root, "lakehouse")
    rows = read_table("gold", "news_market_correlation.jsonl")
    return upsert_gold_correlations(rows)


def sync_market(data_root: str | None = None) -> int:
    if data_root:
        os.environ["LAKEHOUSE_PATH"] = os.path.join(data_root, "lakehouse")
    rows = read_table("silver", "market_prices.jsonl")
    return upsert_market_prices(rows)


def sync_news(data_root: str | None = None) -> int:
    if data_root:
        os.environ["LAKEHOUSE_PATH"] = os.path.join(data_root, "lakehouse")
    rows = read_table("silver", "news.jsonl")
    return upsert_silver_news(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync local lakehouse tables to PostgreSQL")
    parser.add_argument("--data-root", default=os.getenv("DATA_ROOT", "data"))
    parser.add_argument("--init-db", action="store_true", help="Create tables/indexes before syncing")
    parser.add_argument("--skip-news", action="store_true")
    parser.add_argument("--skip-gold", action="store_true")
    parser.add_argument("--skip-market", action="store_true")
    args = parser.parse_args()

    if args.init_db:
        init_db()

    result = {"lakehouse_path": str(lakehouse_root()), "news_rows": 0, "gold_rows": 0, "market_rows": 0}
    if not args.skip_news:
        result["news_rows"] = sync_news(args.data_root)
    if not args.skip_gold:
        result["gold_rows"] = sync_gold(args.data_root)
    if not args.skip_market:
        result["market_rows"] = sync_market(args.data_root)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
