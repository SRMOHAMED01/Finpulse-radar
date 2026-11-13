"""DLQ inspection consumer for processing.dlq messages."""

from __future__ import annotations

import argparse
import json
import os

from confluent_kafka import Consumer, KafkaError

from streaming.topics import require_known_topic


def run(
    bootstrap: str = "localhost:9092",
    topic: str = "processing.dlq",
    group_id: str = "dlq-viewer",
    max_messages: int | None = None,
    poll_timeout: float = 1.0,
    from_beginning: bool = True,
) -> int:
    topic = require_known_topic(topic)
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": group_id,
            "auto.offset.reset": "earliest" if from_beginning else "latest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe([topic])
    seen = 0
    try:
        while max_messages is None or seen < max_messages:
            msg = consumer.poll(poll_timeout)
            if msg is None:
                if max_messages is None:
                    continue
                break
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                print(f"error: {msg.error()}")
                continue
            seen += 1
            raw = msg.value().decode("utf-8") if msg.value() is not None else ""
            try:
                payload = json.loads(raw)
                print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
            except json.JSONDecodeError:
                print(raw)
            consumer.commit(message=msg, asynchronous=False)
    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()
    return seen


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect messages from a Kafka DLQ topic")
    parser.add_argument("--bootstrap", default=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"))
    parser.add_argument("--topic", default="processing.dlq")
    parser.add_argument("--group-id", default=os.getenv("KAFKA_DLQ_GROUP_ID", "dlq-viewer"))
    parser.add_argument("--max-messages", type=int, default=None)
    parser.add_argument("--poll-timeout", type=float, default=1.0)
    parser.add_argument("--latest", action="store_true", help="Read from latest offsets instead of beginning")
    args = parser.parse_args()
    count = run(
        bootstrap=args.bootstrap,
        topic=args.topic,
        group_id=args.group_id,
        max_messages=args.max_messages,
        poll_timeout=args.poll_timeout,
        from_beginning=not args.latest,
    )
    print(f"messages_read={count}")


if __name__ == "__main__":
    main()
