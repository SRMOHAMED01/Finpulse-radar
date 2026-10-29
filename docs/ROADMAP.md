# Roadmap FinPulse Radar - 8 semaines

## Objectif
Construire un MVP complet : collecte -> Kafka -> Spark/Delta -> NLP/correlation -> API/OpenSearch -> Azure/CI -> dashboard. Rythme : 2-3 h/jour.

## Ce que tu dois faire
1. Suis les semaines dans l'ordre. Coche chaque case dans ce fichier.
2. Ne passe a la semaine suivante que si la VALIDATION de la semaine est OK.
3. Univers volontairement petit : 20 a 50 entreprises cotees et 2-3 sources autorisees.

## Validation
Fin de semaine 8 : un repo avec docker-compose, tests verts, README, metriques de latence et dashboard.

## Indices
- Priorite : MVP local -> Data Engineering -> Intelligence -> Restitution -> Cloud.
- Si tu es en retard, coupe le graphe de relations et OpenSearch, jamais la qualite des donnees.

---
## Semaine 1 - Fondations et collecte
Fichiers : `docker-compose.yml`, `ingestion/news_crawler/*`, `ingestion/market_collectors/*`, `ingestion/web_scraper/*`
- [ ] Creer le depot GitHub, `.gitignore`, `.env.example`
- [ ] Lancer Kafka + Postgres avec `docker compose up -d`
- [ ] Spider Scrapy sur UNE source autorisee (verifie `robots.txt` et CGU)
- [ ] Collecteur de prix OHLCV sur UNE API
- [ ] Sauvegarder les donnees brutes en JSON (dossier `data/raw/`)
Validation : 100 articles + les cours de 5 entreprises sauvegardes en JSON.

## Semaine 2 - Pipeline et qualite
Fichiers : `streaming/schemas/*`, `ingestion/common/*`, `tests/unit/*`, `tests/data_quality/*`
- [ ] Ecrire les 2 JSON Schema (news, market)
- [ ] Tous les timestamps en UTC ISO 8601
- [ ] `event_id` stable + `content_hash` pour la deduplication
- [ ] Table de correspondance nom d'entreprise -> ticker
- [ ] Retries avec backoff + gestion des erreurs
- [ ] Tests unitaires + tests de qualite
Validation : relancer le crawl 2 fois ne cree aucun doublon.

## Semaine 3 - Kafka
Fichiers : `streaming/topics.py`, `streaming/producers/*`, `streaming/consumers/*`
- [ ] Creer les topics `news.raw`, `market.raw`, `processing.dlq`
- [ ] Les collecteurs publient dans Kafka (cle = ticker ou source)
- [ ] Comprendre offsets, consumer groups, rejeu
- [ ] Messages invalides -> DLQ avec la raison de l'erreur
- [ ] Mesurer la latence ingestion -> Kafka
Validation : je peux rejouer un topic depuis le debut sans casser le resultat.

## Semaine 4 - Spark et Lakehouse
Fichiers : `processing/spark_jobs/*`, `lakehouse/*`
- [ ] Job Bronze : Kafka -> Delta (donnee brute + metadonnees)
- [ ] Job Silver : nettoyage, deduplication, normalisation
- [ ] Ecriture idempotente (MERGE sur `event_id`)
- [ ] Watermark pour les donnees tardives
- [ ] Test de rejeu
Validation : rejouer 2 fois le meme lot donne le meme nombre de lignes en Silver.

## Semaine 5 - Intelligence financiere
Fichiers : `processing/nlp/*`, `processing/correlation_engine/*`, `processing/spark_jobs/gold_correlation.py`
- [ ] Detection d'entreprises (spaCy + dictionnaire de tickers)
- [ ] Sentiment (modele financier, ex. FinBERT)
- [ ] Classification d'evenements (regles simples d'abord)
- [ ] Rendements sur 5 min / 1 h / 1 jour apres publication
- [ ] Anomalies de volume (z-score)
- [ ] Table Gold `news_market_correlation` avec preuves
Validation : pour 1 article, je retrouve entreprise, sentiment, rendement et lien source.

## Semaine 6 - Recherche et API
Fichiers : `apps/api/*`, indexation OpenSearch
- [ ] Indexer les articles dans OpenSearch
- [ ] Endpoints FastAPI : `/health`, `/events`, `/prices`, `/search`
- [ ] Filtres (ticker, dates, sentiment) et pagination
- [ ] Tests de performance simples
Validation : `/search?q=resultats` renvoie des articles en moins de 500 ms.

## Semaine 7 - Azure et DevOps
Fichiers : `infrastructure/*`, `.github/workflows/ci.yml`, `orchestration/dags/*`
- [ ] Dockerfiles des services
- [ ] CI : lint + tests a chaque push
- [ ] Airflow : DAGs d'ingestion
- [ ] ADLS Gen2 + Key Vault (secrets)
- [ ] Logs, alertes, monitoring
Validation : un push sur GitHub lance la CI et elle passe.

## Semaine 8 - Dashboard et finalisation
Fichiers : `apps/dashboard/*`, `docs/adr/*`, `README.md`
- [ ] Dashboard Power BI (ou React) : evenements, sentiment, correlations
- [ ] ADR (decisions d'architecture) a jour
- [ ] Metriques mesurees dans le README
- [ ] Demo de 3 minutes (video ou GIF)
Validation : quelqu'un d'autre peut lancer le projet avec le README seul.
