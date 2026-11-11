import json
from datetime import datetime, timezone

from confluent_kafka import Producer
from jsonschema import ValidationError

from streaming.schemas import validate_payload
from streaming.topics import require_known_topic


class EventProducer:
    def __init__(self, bootstrap="localhost:9092"):
        self.producer = Producer({
            "bootstrap.servers": bootstrap,
            "enable.idempotence": True,
            "acks": "all",
        })

    def _delivery(self, err, msg):
        if err:
            print(f"delivery failed: {err}")
        else:
            print(f"delivered to {msg.topic()} [{msg.partition()}]")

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

    def close(self):
        self.producer.flush()
