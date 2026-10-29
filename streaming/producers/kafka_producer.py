# ============================================================
# Producer Kafka avec validation de schema
# ============================================================
#
# OBJECTIF
# Publier un evenement valide dans le bon topic, avec la bonne cle.
#
# CE QUE TU DOIS FAIRE
# 1. Cree un `Producer` avec `enable.idempotence=True` et `acks=all`.
# 2. Avant d'envoyer, valide le message avec le JSON Schema du topic.
# 3. Choisis la cle : ticker pour market.raw, source ou event_id pour news.raw.
# 4. Ajoute un `delivery callback` qui logue succes et echecs.
# 5. Si le message est invalide : envoie-le dans `processing.dlq` avec `error_reason`.
# 6. Appelle `flush()` a la fin.
#
# VALIDATION (c'est fini quand...)
# Un message valide arrive dans `news.raw`, un message invalide arrive dans `processing.dlq` avec la raison.
#
# INDICES
# - Un message DLQ garde l'original + topic d'origine + raison + horodatage.
# ============================================================

import json
from confluent_kafka import Producer
from jsonschema import validate, ValidationError


class EventProducer:
    def __init__(self, bootstrap="localhost:9092"):
        self.producer = Producer({
            "bootstrap.servers": bootstrap,
            "enable.idempotence": True,
            "acks": "all",
        })

    def send(self, topic: str, key: str, payload: dict, schema: dict):
        # TODO 1 : valider avec jsonschema.validate
        # TODO 2 : en cas d'erreur -> send_to_dlq
        # TODO 3 : producer.produce(topic, key=key, value=json.dumps(payload), on_delivery=...)
        raise NotImplementedError

    def send_to_dlq(self, original_topic: str, payload: dict, reason: str):
        # TODO
        raise NotImplementedError

    def close(self):
        self.producer.flush()
