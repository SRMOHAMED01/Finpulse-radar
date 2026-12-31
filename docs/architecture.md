# FinPulse Radar architecture

The reference workflow runs locally in Python. Collection, derived tables, and API serving share a single project directory. Kafka and PostgreSQL can be added independently for transport and serving.

## Data flow

```mermaid
flowchart LR
    Sources[Scrapy and market collector] --> Raw[(Raw JSON)]
    Sources -->|Optional publishing| Kafka[(Kafka raw topics)]
    Kafka --> Consumer[Raw ingest consumer]
    Consumer --> Raw
    Consumer -->|Rejected messages| DLQ[(Dead-letter queue)]
    Raw --> Pipeline[Local Python pipeline]
    Pipeline --> Bronze[(Bronze raw tables)]
    Pipeline --> Silver[(Silver news and prices)]
    Pipeline --> Gold[(Gold news and price associations)]
    Silver --> API[FastAPI]
    Gold --> API
    Silver -->|Optional sync| PostgreSQL[(PostgreSQL serving tables)]
    Gold -->|Optional sync| PostgreSQL
    PostgreSQL --> API
    API --> Dashboard[Browser dashboard]
    Silver -->|Optional news indexing| OpenSearch[(OpenSearch)]
```

## Processing and serving

| Stage | Behavior |
| --- | --- |
| Raw | The crawler and collector write JSON under `data/raw/`. The Kafka consumer validates incoming payloads, writes files, and can rebuild the tables. |
| Bronze | The Python pipeline reads and validates raw records against the schemas under `streaming/schemas/`. Local Bronze retains the deduplicated records. |
| Silver | Articles receive dictionary-based ticker extraction and rule-based sentiment and event labels. Market records supply timestamps, OHLCV values, currencies, and sources. |
| Gold | Each detected article and ticker pair gets a record with available returns, volume statistics, and a heuristic relevance score. The return calculation uses closes at or before the time boundaries with coverage through the target horizon. |
| Serving | FastAPI reads Silver and Gold from JSONL by default. The sync script populates PostgreSQL for optional database-backed serving. The dashboard uses the same API as other clients. |

The pipeline deduplicates news by `event_id` and prices by `(ticker, ts, source)`. It replaces each derived JSONL file after writing a complete temporary file. Reprocessing the same raw inputs produces the same local tables. Kafka delivers at least once, so stable file paths and deduplication also support replay. The three layers rebuild as separate files.

`POST /prices` writes straight to the serving store. Prefer raw ingestion followed by a rebuild when you need price data included in the end-to-end workflow.

## Infrastructure scope

Docker Compose defines Kafka, its local browser UI, and PostgreSQL. OpenSearch indexing is available separately from the API search path. The repository includes Spark/Delta jobs, Airflow DAGs, monitoring configuration, and Azure infrastructure assets for development and integration. The reference local demo requires none of these services.

See the [project README](../README.md) for run commands, [data contracts](data_contracts.md) for fields and keys, and the [roadmap](ROADMAP.md) for planned integration work.
