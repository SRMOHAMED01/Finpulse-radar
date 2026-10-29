import json
from datetime import datetime, timezone
from confluent_kafka import Producer
from jsonschema import validate, ValidationError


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

    def send(self, topic, key, payload, schema):
        try:
            validate(instance=payload, schema=schema)
        except ValidationError as e:
            self.send_to_dlq(topic, payload, str(e.message))
            return False
        self.producer.produce(topic, key=key, value=json.dumps(payload), on_delivery=self._delivery)
        return True

    def send_to_dlq(self, original_topic, payload, reason):
        dlq_msg = {
            "original_topic": original_topic,
            "payload": payload,
            "error_reason": reason,
            "failed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        self.producer.produce("processing.dlq", key=None, value=json.dumps(dlq_msg), on_delivery=self._delivery)

    def close(self):
        self.producer.flush()
