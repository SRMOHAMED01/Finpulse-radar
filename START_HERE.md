# START HERE - ordre de travail

Regle d'or : ne commence PAS par le dashboard ou Azure. Prouve d'abord que le pipeline marche de bout en bout en local.

## Ordre des fichiers (un concept a la fois)

### Etape 0 - Fondations (jour 1)
1. `.gitignore`, `.env.example`, `Makefile`, `requirements.txt`
2. `docker-compose.yml` (lance Kafka + Postgres seulement)
3. `docs/architecture.md` (recopie ton schema)

### Etape 1 - Collecte (semaine 1)
4. `ingestion/news_crawler/finpulse_news/items.py`
5. `ingestion/news_crawler/finpulse_news/spiders/news_spider.py`
6. `ingestion/news_crawler/finpulse_news/pipelines.py`
7. `ingestion/market_collectors/base_collector.py` puis `prices_collector.py`
8. `ingestion/web_scraper/playwright_scraper.py` (seulement pour les pages JS)

### Etape 2 - Qualite (semaine 2)
9. `streaming/schemas/*.json` + `docs/data_contracts.md`
10. `ingestion/common/` (ids, hash, UTC)
11. `tests/unit/*` et `tests/data_quality/*`

### Etape 3 - Kafka (semaine 3)
12. `streaming/topics.py`, `producers/kafka_producer.py`, `consumers/dlq_consumer.py`

### Etape 4 - Spark + Lakehouse (semaine 4)
13. `processing/spark_jobs/bronze_ingest.py` -> `silver_news.py` -> `silver_market.py`

### Etape 5 - Intelligence (semaine 5)
14. `processing/nlp/*` puis `processing/correlation_engine/*` puis `spark_jobs/gold_correlation.py`

### Etape 6 - Serving (semaine 6)
15. `apps/api/*` et indexation OpenSearch

### Etape 7 - Cloud/DevOps (semaine 7)
16. `infrastructure/*`, `.github/workflows/ci.yml`, `orchestration/dags/*`

### Etape 8 - Finalisation (semaine 8)
17. `apps/dashboard/`, `docs/adr/*`, `README.md`

## Methode pour chaque fichier
1. Lis l'en-tete (OBJECTIF / CE QUE TU DOIS FAIRE / VALIDATION).
2. Ecris la version la plus SIMPLE qui marche.
3. Teste-la a la main.
4. Seulement apres, ajoute des tests puis des optimisations.
