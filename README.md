# FinPulse Radar

FinPulse Radar is a local-first research tool for exploring what happened to a stock around the time financial news was published. It links articles to ticker symbols, classifies events and sentiment with rules, and measures available price moves over 5-minute, 1-hour, and 1-day windows. A FastAPI dashboard lets you inspect the article, the associated returns, and the underlying closing-price history.

Temporal association is not evidence of causation. Relevance scores are exploratory, and records labeled **Synthetic demo** are generated samples.

## Run the demo

From the project directory containing this README, use Python 3.11 or newer. The following PowerShell commands create an environment and start the demo without Docker, API keys, or a market-data account.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn jsonschema
.\.venv\Scripts\python.exe -m scripts.generate_demo_data
.\.venv\Scripts\python.exe -m processing.local_pipeline
.\.venv\Scripts\python.exe -m uvicorn apps.api.main:app --reload
```

On macOS or Linux, use `./.venv/bin/python` in place of `.\.venv\Scripts\python.exe`. Open [the dashboard](http://127.0.0.1:8000/dashboard) or the [interactive API docs](http://127.0.0.1:8000/docs).

1. Choose **AAPL** or **MSFT** in Closing prices. Use the slider to inspect individual recorded closes. If several sources or currencies are available, choose the price series separately.
2. In Latest market events, search by headline or article text and combine the search with ticker and sentiment filters.
3. Open an event's **Details** to see its source, article text, relevance scores, and available return windows. Missing observations are shown as unavailable.
4. Use **Refresh data** after collecting inputs and rebuilding the tables. Data sources shows the API connection, read backend, last successful refresh, and price coverage.

## How it works

```mermaid
flowchart LR
    A[News and OHLCV inputs] --> R[(Raw JSON)]
    R --> B[(Bronze raw records)]
    B --> S[(Silver enriched news and prices)]
    S --> G[(Gold article and ticker associations)]
    S --> F[FastAPI]
    G --> F
    F --> D[Research dashboard]
```

| Directory | Responsibility |
| --- | --- |
| `ingestion/` | Collect market candles and crawl permitted news sources. |
| `processing/` | Validate and deduplicate data, enrich articles, and calculate returns, volume signals, and relevance scores. |
| `streaming/` | Define raw message schemas, Kafka topics, producers, consumers, and the dead-letter queue. |
| `apps/api/`, `apps/dashboard/` | Serve data through FastAPI and a browser dashboard with no separate frontend build. |
| `infrastructure/`, `orchestration/` | Provide service configuration, Dockerfiles, Azure templates, and Airflow DAGs. |

The generator writes input files under `data/raw/`. The local processor rebuilds the Bronze, Silver, and Gold JSONL tables in `data/lakehouse/`. Article deduplication uses the event ID. Candle deduplication uses ticker, timestamp, and source.

For each article and ticker, the local processor uses the latest close at or before publication as the baseline. A return requires a later observation within the selected window and candle coverage through the window's end. Daily candle data commonly leaves short windows unavailable. The score combines time proximity, price-move magnitude, volume deviation, and sentiment strength, with a bonus when sentiment and return have the same direction.

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /health`, `GET /stats` | Check API status, table counts, and ticker coverage. |
| `GET /events?q=earnings&ticker=AAPL&sentiment=positive&limit=8&offset=0` | Search and filter events with pagination. |
| `GET /events/{event_id}` | Fetch an enriched article and its associated signals. |
| `GET /prices/{ticker}?start=2026-10-29T14:00:00Z&end=2026-10-30T14:00:00Z` | Fetch chronologically ordered OHLCV records with optional inclusive time bounds. |
| `POST /prices` | Validate and upsert a candle directly in the serving store. A local rebuild replaces the Silver table from raw inputs. Use raw ingestion for candles that must survive rebuilds and contribute to Gold. |
| `GET /search?q=earnings&ticker=AAPL&limit=10` | Search article titles and bodies with an optional ticker. |

## Collect data and run optional services

Install `requirements.txt` for the broader project tooling and test suite. Run the commands below from the project directory with the environment activated.

- **Market data** — Run `python -m ingestion.market_collectors.prices_collector --tickers AAPL MSFT` to collect daily candles through the Yahoo Chart endpoint. Run `python -m processing.local_pipeline` to rebuild the serving tables.
- **News** — Run `make crawl START_URL=<permitted-listing-url>` in a shell with Make. The Scrapy crawler honors robots.txt. Check the source's terms and use a source that permits collection.
- **Kafka** — Start the local broker with `docker compose up -d kafka`, then run `python -m streaming.topics`. The market collector accepts `--publish-kafka` and the crawler reads `ENABLE_KAFKA`. Run `python -m streaming.consumers.raw_ingest_consumer --run-pipeline` to consume raw topics into files and rebuild the tables. Inspect rejected messages with `python -m streaming.consumers.dlq_consumer --max-messages 50`.
- **PostgreSQL** — Start `docker compose up -d postgres`, then run `python -m scripts.sync_lakehouse_to_postgres --init-db`. Set `API_READ_BACKEND=postgres` and the connection variables in the API process environment. See [the environment template](.env.example). Local JSONL is the default, and `LAKEHOUSE_PATH` overrides its directory.
- **OpenSearch** — The indexing script syncs local articles to a separately running OpenSearch service. The dashboard and `/search` currently query the configured serving backend.

Run `python -m pytest -q` for the tests. For the system design and further work, see [Architecture](docs/architecture.md), [Data contracts](docs/data_contracts.md), and [Roadmap](docs/ROADMAP.md).
