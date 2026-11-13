import json
import logging
from datetime import datetime, timezone

from confluent_kafka import Producer
from jsonschema import ValidationError

from streaming.schemas import validate_payload
from streaming.topics import require_known_topic

logger = logging.getLogger(__name__)


class EventProducer:
    def __init__(self, bootstrap="localhost:9092"):
        self.producer = Producer({
            "bootstrap.servers": bootstrap,
            "enable.idempotence": True,
            "acks": "all",
        })
        self.delivery_errors = 0

    def _delivery(self, err, msg):
        if err:
            self.delivery_errors += 1
            logger.error("Kafka delivery failed: %s", err)
        else:
            logger.debug("Delivered to %s [%s]", msg.topic(), msg.partition())

    def send(self, topic, key, payload, schema=None):
        try:
            topic = require_known_topic(topic)
            if schema is not None:
                from jsonschema import validate
                validate(instance=payload, schema=schema)
            else:
                validate_payload(payload, topic)
        except (ValidationError, KeyError, TypeError, ValueError) as exc:
            reason = getattr(exc, "message", str(exc))
            self.send_to_dlq(topic, payload, reason)
            return False
        self.producer.produce(topic, key=key, value=json.dumps(payload), on_delivery=self._delivery)
        self.producer.poll(0)
        return True

    def send_to_dlq(self, original_topic, payload, reason):
        dlq_topic = require_known_topic("processing.dlq")
        dlq_msg = {
            "original_topic": original_topic,
            "payload": payload,
            "error_reason": reason,
            "failed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        self.producer.produce(dlq_topic, key=None, value=json.dumps(dlq_msg), on_delivery=self._delivery)
        self.producer.poll(0)

    def close(self):
        self.producer.flush(10)

