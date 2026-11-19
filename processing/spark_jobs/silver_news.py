"""Silver news Spark job scaffold.

Reads Bronze news records, validates/deduplicates by event_id, applies lightweight
enrichment hooks, and writes a Silver Delta table.
"""

from __future__ import annotations

import argparse
import json

from processing.nlp.entity_extractor import extract
from processing.nlp.event_classifier import classify
from processing.nlp.sentiment import analyze
from processing.spark_jobs.common import get_spark, lakehouse_path
from streaming.schemas import ValidationError, validate_payload


def transform_news_payloads(payloads: list[dict]) -> list[dict]:
    seen = set()
    records = []
    for payload in payloads:
        validate_payload(payload, "news.raw")
        event_id = payload.get("event_id")
        if not event_id or event_id in seen:
            continue
        seen.add(event_id)
        enriched = dict(payload)
        text = f"{payload.get('title', '')} {payload.get('body') or ''}".strip()
        enriched["entities"] = extract(text)
        enriched["sentiment"] = analyze(text)
        enriched["classification"] = classify(text)
        records.append(enriched)
    return records


def run() -> dict:
    spark = get_spark("finpulse-silver-news")
    bronze_path = lakehouse_path("bronze", "news_raw")
    output_path = lakehouse_path("silver", "news")
    try:
        bronze_df = spark.read.format("delta").load(bronze_path)
    except (RuntimeError, OSError):
        spark.stop()
        return {"rows_written": 0, "output": output_path, "status": "bronze_table_missing"}

    payloads = []
    for row in bronze_df.select("raw_payload").collect():
        try:
            payloads.append(json.loads(row[0]))
        except (TypeError, json.JSONDecodeError):
            continue
    try:
        records = transform_news_payloads(payloads)
    except ValidationError:
        spark.stop()
        raise
    if records:
        spark.createDataFrame(records).dropDuplicates(["event_id"]).write.format("delta").mode("overwrite").save(output_path)
    spark.stop()
    return {"rows_written": len(records), "output": output_path, "status": "ok"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Silver news Delta table from Bronze")
    parser.parse_args()
    print(json.dumps(run(), indent=2))


if __name__ == "__main__":
    main()


