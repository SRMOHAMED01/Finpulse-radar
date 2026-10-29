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

.PHONY: up down logs topics test lint crawl

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

topics:
	python -m streaming.topics

test:
	pytest -q

lint:
	ruff check .

crawl:
	cd ingestion/news_crawler && scrapy crawl news
