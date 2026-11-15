# ============================================================
# Raccourcis de commandes
# ============================================================
#
# OBJECTIF
# Un seul mot pour lancer les taches repetitives.
#
# CE QUE TU DOIS FAIRE
# 1. Complete la cible `crawl` quand ton spider existe.
# 2. Ajoute `spark-bronze`, `spark-silver`, `spark-gold` quand les jobs existent.
# 3. Garde `make test` toujours vert avant de committer.
#
# VALIDATION (c'est fini quand...)
# `make up` lance l'infra, `make test` lance les tests.
# ============================================================

.PHONY: up down logs topics consume-raw consume-dlq sync-db test lint crawl market demo pipeline api

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

topics:
	python -m streaming.topics

consume-raw:
	python -m streaming.consumers.raw_ingest_consumer --run-pipeline

consume-dlq:
	python -m streaming.consumers.dlq_consumer --max-messages 50

sync-db:
	python scripts/sync_lakehouse_to_postgres.py --init-db


test:
	pytest -q

lint:
	ruff check .

crawl:
	@test -n "$(START_URL)" || (echo "Set START_URL to a permitted news listing URL" && exit 1)
	cd ingestion/news_crawler && PYTHONPATH=../.. scrapy crawl news -a start_url="$(START_URL)"

market:
	python -m ingestion.market_collectors.prices_collector --tickers AAPL MSFT

demo:
	python scripts/generate_demo_data.py
	python -m processing.local_pipeline

pipeline:
	python -m processing.local_pipeline

api:
	uvicorn apps.api.main:app --reload
