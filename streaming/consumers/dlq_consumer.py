from confluent_kafka import Consumer


def run(bootstrap="localhost:9092", topic="processing.dlq"):
    c = Consumer({
        "bootstrap.servers": bootstrap,
        "group.id": "dlq-viewer",
        "auto.offset.reset": "earliest",
    })
    c.subscribe([topic])
    try:
        while True:
            msg = c.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print("error:", msg.error())
                continue
            print(msg.value().decode("utf-8"))
    except KeyboardInterrupt:
        pass
    finally:
        c.close()


if __name__ == "__main__":
    run()
