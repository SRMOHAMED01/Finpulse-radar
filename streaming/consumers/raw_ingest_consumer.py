"""Consume Kafka raw topics and persist validated payloads to data/raw.

This bridges the Kafka transport path to the local JSON pipeline by writing the
same raw file layout the pipeline already reads.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from confluent_kafka import Consumer, KafkaError

from processing.local_pipeline import run_pipeline
from streaming.schemas import ValidationError, validate_payload
from streaming.topics import require_known_topic

logger = logging.getLogger(__name__)

RAW_TOPICS = ("news.raw", "market.raw")


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def save_news_raw(record: dict[str, Any], data_root: str | Path = "data") -> Path:
    validate_payload(record, "news.raw")
    event_id = record.get("event_id")
    if not event_id:
        raise ValueError("news.raw record missing event_id")
    collected = str(record.get("collected_at") or "")[:10] or "unknown"
    path = Path(data_root) / "raw" / "news" / collected / f"{event_id}.json"
    _atomic_write_json(path, record)
    return path


def save_market_raw(record: dict[str, Any], data_root: str | Path = "data") -> Path:
    validate_payload(record, "market.raw")
    required = ("ticker", "ts", "source")
    missing = [field for field in required if record.get(field) in (None, "")]
    if missing:
        raise ValueError(f"market.raw record missing fields: {missing}")
    ts = str(record["ts"])
    day = ts[:10] or "unknown"
    key = f"{record['ticker']}|{ts}|{record['source']}"
    filename = hashlib.sha256(key.encode("utf-8")).hexdigest() + ".json"
    path = Path(data_root) / "raw" / "market" / day / filename
    _atomic_write_json(path, record)
    return path


def ingest_record(topic: str, record: dict[str, Any], data_root: str | Path = "data") -> Path:
    topic = require_known_topic(topic)
    if topic == "news.raw":
        return save_news_raw(record, data_root)
    if topic == "market.raw":
        return save_market_raw(record, data_root)
    raise ValueError(f"Topic {topic} is not a raw ingest topic")


def _decode_message(msg) -> tuple[str, dict[str, Any]]:
    topic = msg.topic()
    value = msg.value()
    if value is None:
        raise ValueError("Empty Kafka message value")
    payload = json.loads(value.decode("utf-8"))
    if not isinstance(payload, dict):
        raise TypeError("Kafka message payload must be a JSON object")
    return topic, payload


def consume_raw(
    bootstrap: str = "localhost:9092",
    topics: Iterable[str] = RAW_TOPICS,
    group_id: str = "finpulse-raw-ingest",
    data_root: str | Path = "data",
    max_messages: int | None = None,
    poll_timeout: float = 1.0,
    rebuild_pipeline: bool = False,
) -> dict[str, int]:
    topic_list = [require_known_topic(t) for t in topics]
    for topic in topic_list:
        if topic not in RAW_TOPICS:
            raise ValueError(f"Unsupported raw ingest topic: {topic}")

    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": group_id,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe(topic_list)
    stats = {"consumed": 0, "saved": 0, "invalid": 0, "errors": 0}
    processed_since_build = 0
    try:
        while max_messages is None or stats["consumed"] < max_messages:
            msg = consumer.poll(poll_timeout)
            if msg is None:
                if max_messages is None:
                    continue
                break
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                stats["errors"] += 1
                logger.error("Kafka consumer error: %s", msg.error())
                continue
            stats["consumed"] += 1
            try:
                topic, payload = _decode_message(msg)
                ingest_record(topic, payload, data_root)
                stats["saved"] += 1
                processed_since_build += 1
                consumer.commit(message=msg, asynchronous=False)
            except (ValidationError, ValueError, TypeError, json.JSONDecodeError) as exc:
                stats["invalid"] += 1
                logger.warning("Skipping invalid message on %s: %s", msg.topic(), exc)
            except Exception:
                stats["errors"] += 1
                logger.exception("Failed to ingest message on %s", msg.topic())
        if rebuild_pipeline and processed_since_build:
            run_pipeline(data_root)
    finally:
        consumer.close()
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Consume news.raw/market.raw and persist to data/raw")
    parser.add_argument("--bootstrap", default=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"))
    parser.add_argument("--topics", nargs="+", default=list(RAW_TOPICS), choices=list(RAW_TOPICS))
    parser.add_argument("--group-id", default=os.getenv("KAFKA_RAW_GROUP_ID", "finpulse-raw-ingest"))
    parser.add_argument("--data-root", default=os.getenv("DATA_ROOT", "data"))
    parser.add_argument("--max-messages", type=int, default=None, help="Stop after consuming N messages")
    parser.add_argument("--poll-timeout", type=float, default=1.0)
    parser.add_argument("--run-pipeline", action="store_true", help="Rebuild local lakehouse after ingest")
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()

    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO), format="%(levelname)s %(message)s")
    stats = consume_raw(
        bootstrap=args.bootstrap,
        topics=args.topics,
        group_id=args.group_id,
        data_root=args.data_root,
        max_messages=args.max_messages,
        poll_timeout=args.poll_timeout,
        rebuild_pipeline=args.run_pipeline,
    )
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()