# FinPulse Radar

FinPulse Radar is a local-first financial news and market-data pipeline. It stores raw news and OHLCV records, enriches news with rule-based entity/sentiment/event signals, calculates available post-publication return windows, and serves the results through FastAPI.

> A temporal association is not evidence of causation. Scores are exploratory signals, not investment advice.

## Run the local demo

Requires Python 3.11+ and the packages in `requirements.txt`.

1. Install dependencies: `pip install -r requirements.txt`
2. Generate clearly labeled synthetic inputs and build Bronze/Silver/Gold tables: `python scripts/generate_demo_data.py` then `python -m processing.local_pipeline` (or `make demo` where Make is available).
3. Start the API: `uvicorn apps.api.main:app --reload` (or `make api`).
4. Open `http://127.0.0.1:8000/docs`.

The demo writes raw JSON under `data/raw/` and derived JSONL under `data/lakehouse/`. Re-running the processor rebuilds the derived tables deterministically and deduplicates by stable event/price keys.

## API

- `GET /health`
- `GET /stats` (table counts, lakehouse path, detected tickers, read backend)
- `GET /dashboard` (minimal local read-only dashboard UI)
- `GET /events?ticker=AAPL&sentiment=positive&limit=20&offset=0`
- `GET /events/{event_id}`
- `GET /prices/{ticker}?start=2026-10-29T14:00:00Z&end=2026-10-30T14:00:00Z`
- `GET /search?q=earnings&ticker=AAPL&limit=10`

Tables are read from local JSONL under `LAKEHOUSE_PATH` (default `data/lakehouse`) by default. Set `API_READ_BACKEND=postgres` to read news, correlations, market/gold counts, and prices from PostgreSQL (with JSONL fallback on errors). Missing tables return empty result sets.

## Tests and optional infrastructure

- Tests: `python -m pytest -q`
- Optional local Kafka/Postgres: `docker compose up -d`; Kafka topics: `python -m streaming.topics`; consume raw topics to `data/raw/`: `python -m streaming.consumers.raw_ingest_consumer --run-pipeline` (or `make consume-raw`); inspect DLQ: `python -m streaming.consumers.dlq_consumer --max-messages 50` (or `make consume-dlq`); sync local lakehouse to PostgreSQL: `python scripts/sync_lakehouse_to_postgres.py --init-db` (requires running Postgres).
- Optional permitted news source crawl: set `START_URL` and run `make crawl`. Scrapy obeys robots.txt and its configured delay; review each source's terms before use.
- Live market collection: `python -m ingestion.market_collectors.prices_collector --tickers AAPL MSFT --start 2026-10-01T00:00:00Z --end 2026-11-01T00:00:00Z`. This uses Yahoo's chart endpoint; provider availability and terms may change.

## Current scope and known limitations

The local JSON pipeline, rule-based enrichment, correlation output, read API, and first local read-only dashboard form the runnable MVP. Kafka producer/topic utilities exist but are not yet wired into the local processor. Spark/Delta jobs, OpenSearch, PostgreSQL persistence, live-source reliability, a production NLP model, Azure deployment, Airflow execution, and a production-grade dashboard are not complete. Market/news demo data is synthetic; it must not be interpreted as real market evidence. See `docs/ROADMAP.md` for remaining milestones.
