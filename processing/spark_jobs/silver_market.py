"""Silver market Spark job scaffold.

Reads Bronze market records, validates OHLCV constraints, deduplicates by
(ticker, ts, source), and writes a Silver Delta table.
"""

from __future__ import annotations

import argparse
import json

from processing.spark_jobs.common import get_spark, lakehouse_path
from streaming.schemas import ValidationError, validate_payload


def transform_market_payloads(payloads: list[dict]) -> list[dict]:
    seen = set()
    records = []
    for payload in payloads:
        validate_payload(payload, "market.raw")
        ticker = str(payload.get("ticker", "")).upper()
        key = (ticker, payload.get("ts"), payload.get("source"))
        if not all(key) or key in seen:
            continue
        high = float(payload["high"])
        low = float(payload["low"])
        volume = float(payload["volume"])
        if high < low or volume < 0 or any(float(payload[f]) <= 0 for f in ("open", "high", "low", "close")):
            raise ValueError(f"Invalid OHLCV values for {key}")
        seen.add(key)
        normalized = dict(payload)
        normalized["ticker"] = ticker
        records.append(normalized)
    return records


def run() -> dict:
    spark = get_spark("finpulse-silver-market")
    bronze_path = lakehouse_path("bronze", "market_raw")
    output_path = lakehouse_path("silver", "market_prices")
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
        records = transform_market_payloads(payloads)
    except ValidationError:
        spark.stop()
        raise
    if records:
        spark.createDataFrame(records).dropDuplicates(["ticker", "ts", "source"]).write.format("delta").mode("overwrite").save(output_path)
    spark.stop()
    return {"rows_written": len(records), "output": output_path, "status": "ok"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Silver market Delta table from Bronze")
    parser.parse_args()
    print(json.dumps(run(), indent=2))


if __name__ == "__main__":
    main()


