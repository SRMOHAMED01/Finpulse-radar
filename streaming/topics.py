# ============================================================
# Creation des topics Kafka
# ============================================================
#
# OBJECTIF
# Creer les topics du projet de facon reproductible (pas a la main).
#
# CE QUE TU DOIS FAIRE
# 1. Liste les topics : `news.raw`, `market.raw`, `processing.dlq` (puis `news.enriched` plus tard).
# 2. Utilise `AdminClient` de confluent-kafka pour les creer s'ils n'existent pas.
# 3. Choisis le nombre de partitions (3 pour commencer) et la retention (7 jours).
# 4. Rends le script idempotent : le relancer ne plante pas.
#
# VALIDATION (c'est fini quand...)
# `python -m streaming.topics` puis kafka-ui (localhost:8080) montre les topics.
# ============================================================

from confluent_kafka.admin import AdminClient, NewTopic

TOPICS = ["news.raw", "market.raw", "processing.dlq"]


def create_topics(bootstrap: str = "localhost:9092"):
    admin = AdminClient({"bootstrap.servers": bootstrap})
    # TODO 1 : lister les topics existants
    # TODO 2 : creer ceux qui manquent (NewTopic(name, num_partitions=3, replication_factor=1))
    # TODO 3 : attendre les futures
    raise NotImplementedError


if __name__ == "__main__":
    create_topics()
