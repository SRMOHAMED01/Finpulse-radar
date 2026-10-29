# TODO - FinPulse Radar

## Phase 0 - Fondations
- [x] Git repo linked to origin
- [x] .gitignore, .env.example, Makefile, requirements.txt
- [ ] docker-compose up (Kafka + Postgres)

## Phase 1 - Collecte
- [ ] Scrapy spider on one authorized source
- [ ] Market collector OHLCV for one API
- [ ] Save raw JSON in data/raw/

## Phase 2 - Qualite
- [x] ids.py (event_id, content_hash, utc)
- [x] retry.py
- [x] tickers.py
- [ ] JSON schemas + data contracts
- [ ] unit + data quality tests

## Phase 3 - Kafka
- [ ] topics creation
- [ ] producers publish with validation + DLQ
- [ ] consumers DLQ

## Phase 4 - Spark + Lakehouse
- [ ] Bronze ingest
- [ ] Silver news/market MERGE
- [ ] replay tests

## Phase 5 - Intelligence
- [ ] NLP entity/sentiment/event
- [ ] windows/returns/anomalies/scoring
- [ ] Gold correlation

## Phase 6 - Serving
- [ ] FastAPI endpoints
- [ ] OpenSearch indexing

## Phase 7 - Cloud/DevOps
- [ ] Dockerfiles
- [ ] CI green
- [ ] Airflow DAGs

## Phase 8 - Finalisation
- [ ] Dashboard
- [ ] ADRs
- [ ] README final + metrics
