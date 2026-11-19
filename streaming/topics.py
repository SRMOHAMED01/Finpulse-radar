from confluent_kafka.admin import AdminClient, NewTopic

TOPICS = ["news.raw", "market.raw", "processing.dlq"]


def is_known_topic(topic: str) -> bool:
    return topic in TOPICS


def require_known_topic(topic: str) -> str:
    if not is_known_topic(topic):
        raise ValueError(f"Unsupported Kafka topic: {topic}. Allowed topics: {TOPICS}")
    return topic


def create_topics(bootstrap: str = "localhost:9092"):
    admin = AdminClient({"bootstrap.servers": bootstrap})
    existing = set(admin.list_topics(timeout=10).topics.keys())
    to_create = [NewTopic(t, num_partitions=3, replication_factor=1) for t in TOPICS if t not in existing]
    if to_create:
        futures = admin.create_topics(to_create)
        for t, f in futures.items():
            try:
                f.result()
            except (RuntimeError, OSError) as e:
                print(f"topic {t}: {e}")
    print("topics ready:", TOPICS)
    return TOPICS


if __name__ == "__main__":
    create_topics()
