"""Bronze ingestion Spark job scaffold.

Reads raw Kafka topics (news.raw, market.raw) and appends records to Bronze
Delta tables with ingestion metadata. Falls back to a clear runtime error when
Spark/Delta dependencies are unavailable.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime

from processing.spark_jobs.common import (
    get_spark,
    kafka_bootstrap_servers,
    lakehouse_path,
)


def _bronze_schema(topic: str):
    from pyspark.sql.types import StringType, StructField, StructType

    base = [
        StructField("kafka_topic", StringType(), False),
        StructField("kafka_key", StringType(), True),
        StructField("raw_payload", StringType(), False),
        StructField("ingested_at", StringType(), False),
    ]
    if topic == "news.raw":
        base.insert(0, StructField("event_id", StringType(), True))
    elif topic == "market.raw":
        base.insert(0, StructField("ticker", StringType(), True))
    return StructType(base)


def run(topic: str = "news.raw", mode: str = "batch", starting_offsets: str = "earliest") -> dict:
    spark = get_spark(f"finpulse-bronze-{topic.replace('.', '-')}")
    bootstrap = kafka_bootstrap_servers()
    ingested_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    output_path = lakehouse_path("bronze", topic.replace(".", "_"))

    reader = (
        spark.readStream if mode == "stream" else spark.read
    ).format("kafka").option("kafka.bootstrap.servers", bootstrap).option("subscribe", topic)
    if mode == "batch":
        reader = reader.option("startingOffsets", starting_offsets).option("endingOffsets", "latest")
    else:
        reader = reader.option("startingOffsets", starting_offsets)

    df = reader.load()
    rows = []
    for record in df.selectExpr("CAST(key AS STRING)", "CAST(value AS STRING)").collect():
        payload = json.loads(record[1]) if record[1] else {}
        row = {
            "kafka_topic": topic,
            "kafka_key": record[0],
            "raw_payload": record[1] or "{}",
            "ingested_at": ingested_at,
        }
        if topic == "news.raw":
            row["event_id"] = payload.get("event_id")
        if topic == "market.raw":
            row["ticker"] = payload.get("ticker")
        rows.append(row)

    if rows:
        out = spark.createDataFrame(rows, schema=_bronze_schema(topic))
        out.write.format("delta").mode("append").save(output_path)
    spark.stop()
    return {"topic": topic, "rows_written": len(rows), "output": output_path, "mode": mode}


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest Kafka raw topic into Bronze Delta table")
    parser.add_argument("--topic", choices=["news.raw", "market.raw"], default="news.raw")
    parser.add_argument("--mode", choices=["batch", "stream"], default="batch")
    parser.add_argument("--starting-offsets", default="earliest")
    args = parser.parse_args()
    print(json.dumps(run(args.topic, args.mode, args.starting_offsets), indent=2))


if __name__ == "__main__":
    main()


