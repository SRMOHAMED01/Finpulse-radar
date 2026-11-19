import json
import logging
import os
from pathlib import Path

from scrapy.exceptions import DropItem

logger = logging.getLogger(__name__)


class FinpulsePipeline:
    def open_spider(self, spider):
        self.seen = set()
        self.out_dir = os.getenv("DATA_ROOT", "../../data")
        self.out_dir = os.path.join(self.out_dir, "raw", "news")
        os.makedirs(self.out_dir, exist_ok=True)

        self.enable_kafka = os.getenv("ENABLE_KAFKA", "false").lower() in {"1", "true", "yes"}
        self.producer = None
        if self.enable_kafka:
            try:
                from streaming.producers.kafka_producer import EventProducer

                bootstrap = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
                self.producer = EventProducer(bootstrap=bootstrap)
                logger.info("Kafka producer initialized for topic news.raw")
            except (ImportError, RuntimeError, OSError) as exc:
                logger.warning("Failed to initialize Kafka producer in pipeline: %s", exc)

    def process_item(self, item, spider):
        required = ("event_id", "source", "url", "title", "published_at", "collected_at", "content_hash")
        if any(not item.get(field) for field in required):
            raise DropItem("missing required fields")
        event_id = item["event_id"]
        if event_id in self.seen:
            raise DropItem("duplicate event_id")
        self.seen.add(event_id)

        # 1. Persist raw JSON file
        date = (item.get("collected_at") or "")[:10] or "unknown"
        folder = Path(self.out_dir) / date
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{event_id}.json"
        temporary_path = path.with_suffix(".json.tmp")
        payload = dict(item)
        temporary_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        os.replace(temporary_path, path)

        # 2. Publish to Kafka if enabled
        if self.producer:
            try:
                self.producer.send(
                    topic="news.raw",
                    key=event_id,
                    payload={
                        "event_id": item["event_id"],
                        "source": item["source"],
                        "url": item["url"],
                        "title": item["title"],
                        "body": item.get("body"),
                        "published_at": item["published_at"],
                        "collected_at": item["collected_at"],
                        "content_hash": item["content_hash"],
                        "language": item.get("language", "en"),
                    },
                )
            except (RuntimeError, OSError, ValueError) as exc:
                logger.error("Error sending item %s to Kafka: %s", event_id, exc)

        return item

    def close_spider(self, spider):
        if self.producer:
            try:
                self.producer.close()
            except (RuntimeError, OSError) as exc:
                logger.warning("Error closing Kafka producer: %s", exc)
