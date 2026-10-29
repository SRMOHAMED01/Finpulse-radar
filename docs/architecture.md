# Architecture FinPulse Radar

## Objectif
Documenter les 6 couches, les 3 flux et les responsabilites de chaque composant.

## Ce que tu dois faire
1. Colle ici ton schema d'architecture (image ou mermaid).
2. Pour chaque couche : 1 phrase de responsabilite + les outils.
3. Decris les 3 flux : A (actualites), B (marches), C (correlation).
4. Ajoute le mapping local -> Azure (Kafka -> Event Hubs, Spark -> Databricks...).
5. Mets a jour ce fichier a chaque changement d'architecture.

## Validation
Un lecteur externe comprend le systeme en 5 minutes.

## Indices
- Principe : decoupler collecte, transport, traitement, stockage, exposition.
- Kafka est at-least-once : l'idempotence se fait a l'ecriture (MERGE).

## Couches
| Couche | Outils | Responsabilite |
|---|---|---|
| Ingestion | Scrapy, Playwright, API | Collecter et publier, sans logique metier |
| Kafka | news.raw, market.raw, processing.dlq | Transporter, rejouer, isoler les erreurs |
| Processing | Spark, spaCy, FinBERT | Nettoyer, dedupliquer, enrichir, correler |
| Lakehouse | Delta Lake | Bronze brut, Silver propre, Gold indicateurs |
| Serving | FastAPI, OpenSearch, PostgreSQL, Power BI | Exposer les resultats |
| Transverse | Docker, CI/CD, Key Vault, monitoring | Industrialiser |

## Schema (mermaid)
```mermaid
flowchart TD
  S[Sources] --> I[Ingestion]
  I --> K[Kafka]
  K --> P[Spark + NLP]
  P --> B[(Bronze)]
  B --> SI[(Silver)]
  SI --> G[(Gold)]
  SI --> O[OpenSearch]
  G --> A[FastAPI + Power BI]
```
