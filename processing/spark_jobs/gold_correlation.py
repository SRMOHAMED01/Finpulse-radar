"""Gold correlation Spark job scaffold.

Joins enriched Silver news with Silver market prices and computes exploratory
post-publication returns and relevance scores. Writes a Gold Delta table.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime

from processing.correlation_engine.anomalies import is_anomaly, volume_zscore
from processing.correlation_engine.scoring import relevance_score
from processing.correlation_engine.windows import WINDOWS, window_return
from processing.spark_jobs.common import get_spark, lakehouse_path


def _parse_ts(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def build_gold_records(news_records: list[dict], market_records: list[dict]) -> list[dict]:
    normalized_market = []
    for record in market_records:
        item = dict(record)
        item["ticker"] = str(item.get("ticker", "")).upper()
        item["ts"] = _parse_ts(item["ts"]) if not isinstance(item.get("ts"), datetime) else item["ts"]
        normalized_market.append(item)
    volumes_by_ticker: dict[str, list[float]] = {}
    for price in normalized_market:
        volumes_by_ticker.setdefault(price["ticker"], []).append(float(price.get("volume", 0) or 0))

    gold = []
    for article in news_records:
        published = _parse_ts(article["published_at"])
        sentiment = float((article.get("sentiment") or {}).get("score", 0.0) or 0.0)
        for entity in article.get("entities") or []:
            ticker = str(entity.get("ticker", "")).upper()
            if not ticker:
                continue
            ticker_prices = [p for p in normalized_market if p.get("ticker") == ticker]
            returns = {}
            for label, horizon in WINDOWS.items():
                result = window_return(ticker_prices, ticker, published, horizon)
                returns[label] = round(result, 8) if result is not None else None
            prior = [p for p in ticker_prices if p["ts"] <= published]
            base = max(prior, key=lambda x: x["ts"], default=None)
            vol_z = volume_zscore(volumes_by_ticker.get(ticker, []), float(base.get("volume", 0) or 0) if base else 0.0)
            ret_5m = returns.get("5m") or 0.0
            score = relevance_score(minutes_after=5, ret=ret_5m, volume_z=vol_z, sentiment=sentiment)
            gold.append({
                "event_id": article.get("event_id"),
                "ticker": ticker,
                "published_at": article.get("published_at"),
                "url": article.get("url"),
                "title": article.get("title"),
                "event_type": (article.get("classification") or {}).get("event_type"),
                "sentiment": article.get("sentiment"),
                "returns": returns,
                "volume_zscore": round(vol_z, 4),
                "volume_anomaly": is_anomaly(vol_z),
                "score": score["score"],
                "score_components": score["components"],
                "warning": "Temporal association is not evidence of causation.",
            })
    return gold


def run() -> dict:
    spark = get_spark("finpulse-gold-correlation")
    news_path = lakehouse_path("silver", "news")
    market_path = lakehouse_path("silver", "market_prices")
    output_path = lakehouse_path("gold", "news_market_correlation")
    try:
        news_df = spark.read.format("delta").load(news_path)
        market_df = spark.read.format("delta").load(market_path)
    except (RuntimeError, OSError):
        spark.stop()
        return {"rows_written": 0, "output": output_path, "status": "silver_tables_missing"}

    news_records = [json.loads(row[0]) if isinstance(row[0], str) else row.asDict(recursive=True) for row in news_df.toJSON().collect()]
    market_records = [json.loads(row[0]) if isinstance(row[0], str) else row.asDict(recursive=True) for row in market_df.toJSON().collect()]
    records = build_gold_records(news_records, market_records)
    if records:
        spark.createDataFrame(records).write.format("delta").mode("overwrite").save(output_path)
    spark.stop()
    return {"rows_written": len(records), "output": output_path, "status": "ok"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Gold correlation Delta table from Silver")
    parser.parse_args()
    print(json.dumps(run(), indent=2))


if __name__ == "__main__":
    main()


