"""Small, dependency-light Bronze/Silver/Gold pipeline for local development.

Raw inputs are JSON files under ``data/raw/news`` and ``data/raw/market``.
Each run rebuilds the derived JSONL tables from those immutable inputs, making
replays deterministic and naturally idempotent.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from processing.correlation_engine.anomalies import is_anomaly, volume_zscore
from processing.correlation_engine.scoring import relevance_score
from processing.correlation_engine.windows import WINDOWS, window_return
from processing.nlp.entity_extractor import extract
from processing.nlp.event_classifier import classify
from processing.nlp.sentiment import analyze
from streaming.schemas import ValidationError, validate_payload


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def _read_json_records(folder: Path) -> list[dict[str, Any]]:
    if not folder.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(folder.rglob("*.json")):
        with path.open(encoding="utf-8") as source:
            value = json.load(source)
        values = value if isinstance(value, list) else [value]
        if not all(isinstance(record, dict) for record in values):
            raise ValueError(f"Expected JSON object(s) in {path}")
        records.extend(values)
    return records


def _write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(prefix=f"{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as output:
            for record in records:
                output.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        os.replace(temp_name, path)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise


def _dedupe(records: list[dict[str, Any]], key_fields: tuple[str, ...]) -> list[dict[str, Any]]:
    unique: dict[tuple[Any, ...], dict[str, Any]] = {}
    for record in records:
        key = tuple(record.get(field) for field in key_fields)
        if any(value is None for value in key):
            raise ValueError(f"Missing deduplication field(s) {key_fields}: {record}")
        unique.setdefault(key, record)
    return list(unique.values())


def run_pipeline(data_root: str | Path = "data") -> dict[str, int]:
    """Build local Bronze, Silver, and Gold JSONL tables and return row counts."""
    root = Path(data_root)
    raw_news = _read_json_records(root / "raw" / "news")
    raw_market = _read_json_records(root / "raw" / "market")

    for record in raw_news:
        try:
            validate_payload(record, "news.raw")
        except ValidationError as exc:
            raise ValueError(f"Invalid news record: {exc.message}") from exc
    for record in raw_market:
        try:
            validate_payload(record, "market.raw")
        except ValidationError as exc:
            raise ValueError(f"Invalid market record: {exc.message}") from exc

    news = _dedupe(raw_news, ("event_id",))
    market = _dedupe(raw_market, ("ticker", "ts", "source"))
    for record in news:
        required = ("event_id", "source", "url", "title", "published_at", "collected_at", "content_hash")
        missing = [field for field in required if not record.get(field)]
        if missing:
            raise ValueError(f"News record missing required fields {missing}: {record}")
        _parse_utc(record["published_at"])
        _parse_utc(record["collected_at"])
    for record in market:
        required = ("ticker", "ts", "open", "high", "low", "close", "volume", "source")
        missing = [field for field in required if record.get(field) is None]
        if missing:
            raise ValueError(f"Market record missing required fields {missing}: {record}")
        _parse_utc(record["ts"])
        if any(float(record[name]) <= 0 for name in ("open", "high", "low", "close")):
            raise ValueError(f"Prices must be positive: {record}")
        if float(record["high"]) < float(record["low"]) or float(record["volume"]) < 0:
            raise ValueError(f"Invalid OHLCV values: {record}")

    silver_news: list[dict[str, Any]] = []
    for record in news:
        enriched = dict(record)
        text = f"{record['title']} {record.get('body') or ''}"
        enriched["entities"] = extract(text)
        enriched["sentiment"] = analyze(text)
        enriched["classification"] = classify(text)
        silver_news.append(enriched)

    normalized_market = [
        {**record, "ticker": record["ticker"].upper(), "ts": _parse_utc(record["ts"])}
        for record in market
    ]
    volumes_by_ticker: dict[str, list[float]] = {}
    for price in normalized_market:
        volumes_by_ticker.setdefault(price["ticker"], []).append(float(price["volume"]))

    gold: list[dict[str, Any]] = []
    for article in silver_news:
        published = _parse_utc(article["published_at"])
        sentiment = float(article["sentiment"]["score"])
        for entity in article["entities"]:
            ticker = entity.get("ticker")
            if not ticker:
                continue
            ticker_prices = [price for price in normalized_market if price["ticker"] == ticker]
            returns: dict[str, float | None] = {}
            for label, horizon in WINDOWS.items():
                result = window_return(ticker_prices, ticker, published, horizon)
                returns[label] = round(result, 8) if result is not None else None
            prior_prices = [price for price in ticker_prices if price["ts"] <= published]
            base_price = max(prior_prices, key=lambda item: item["ts"], default=None)
            base_volume = float(base_price["volume"]) if base_price else 0.0
            vol_z = volume_zscore(volumes_by_ticker.get(ticker, []), base_volume)
            five_minute_return = returns["5m"]
            score = relevance_score(
                minutes_after=5,
                ret=five_minute_return or 0.0,
                volume_z=vol_z,
                sentiment=sentiment,
            )
            gold.append({
                "event_id": article["event_id"],
                "ticker": ticker,
                "published_at": article["published_at"],
                "url": article["url"],
                "title": article["title"],
                "event_type": article["classification"]["event_type"],
                "sentiment": article["sentiment"],
                "returns": returns,
                "volume_zscore": round(vol_z, 4),
                "volume_anomaly": is_anomaly(vol_z),
                "score": score["score"],
                "score_components": score["components"],
                "warning": "Temporal association is not evidence of causation.",
            })

    bronze_dir = root / "lakehouse" / "bronze"
    silver_dir = root / "lakehouse" / "silver"
    gold_dir = root / "lakehouse" / "gold"
    _write_jsonl(bronze_dir / "news_raw.jsonl", news)
    _write_jsonl(bronze_dir / "market_raw.jsonl", market)
    _write_jsonl(silver_dir / "news.jsonl", silver_news)
    _write_jsonl(silver_dir / "market_prices.jsonl", market)
    _write_jsonl(gold_dir / "news_market_correlation.jsonl", gold)
    return {"bronze_news": len(news), "silver_news": len(silver_news), "silver_market": len(market), "gold_correlations": len(gold)}


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build local FinPulse Bronze/Silver/Gold tables")
    parser.add_argument("--data-root", default=os.getenv("DATA_ROOT", "data"))
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.data_root), indent=2))


if __name__ == "__main__":
    main()
