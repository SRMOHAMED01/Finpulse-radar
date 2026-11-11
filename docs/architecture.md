# Architecture FinPulse Radar

## Objectif et perimetre actuel

FinPulse Radar est un pipeline financier local-first qui collecte des actualites et des cours OHLCV, enrichit les articles avec des signaux simples, calcule des rendements apres publication et expose les resultats par API. Le chemin local JSON est le chemin executable de reference. Kafka et les jobs Spark/Delta sont des composants prevus, mais ne sont pas encore relies au pipeline local.

Une correlation temporelle ne prouve pas une causalite. Les scores sont exploratoires et ne constituent pas un conseil en investissement. Les donnees de demonstration synthetiques ne doivent pas etre traitees comme des observations de marche.

## Schema

Le trait plein represente le chemin local implemente; le trait pointille represente le chemin cible avec Kafka et Spark.

```mermaid
flowchart LR
  subgraph Sources
    N[Sources d'actualites autorisees]
    M[Fournisseur de cours OHLCV]
  end

  subgraph Ingestion
    SC[Scrapy]
    MC[Collecteur de prix]
  end

  subgraph Transport
    RAW[(Fichiers JSON bruts)]
    K[Kafka: news.raw / market.raw / processing.dlq]
  end

  subgraph Processing
    LP[Pipeline local: validation, deduplication, NLP et rendements]
    SP[Spark jobs: Bronze / Silver / Gold]
  end

  subgraph Lakehouse
    B[(Bronze)]
    SI[(Silver)]
    G[(Gold: correlations)]
  end

  subgraph Serving
    API[FastAPI]
    USER[Clients / documentation API]
  end

  N --> SC --> RAW
  M --> MC --> RAW
  RAW --> LP
  LP --> B
  LP --> SI
  LP --> G
  SI --> API
  G --> API --> USER
  SC -. publication cible .-> K
  MC -. publication cible .-> K
  K -. lecture cible .-> SP
  SP -. ecriture Delta cible .-> B
  B -. transformations .-> SI
  SI -. agregation .-> G
```

## Les 6 couches

| Couche | Responsabilite | Outils et etat |
|---|---|---|
| Ingestion | Lire les sources, normaliser les enregistrements et les sauvegarder sans y melanger l'analyse financiere. | Scrapy pour les actualites, collecteur Python/HTTP pour les cours; Playwright est reserve aux pages necessitant JavaScript. Collecte locale disponible; sources et conditions d'utilisation a verifier. |
| Transport | Decoupler les producteurs des traitements, permettre le rejeu et isoler les messages invalides. | Kafka et topics `news.raw`, `market.raw`, `processing.dlq` sont optionnels; creation des topics et utilitaires existent, mais les collecteurs ne publient pas encore dans Kafka. |
| Processing | Valider, dedupliquer, enrichir les articles et calculer des indicateurs de rendement/correlation. | Pipeline local Python executable; extraction d'entites par dictionnaire de tickers, sentiment et classification par regles. Les jobs Spark existent comme squelette; FinBERT n'est pas integre. |
| Lakehouse | Conserver les entrees brutes et les vues transformees en couches Bronze, Silver et Gold. | Aujourd'hui JSON sous `data/raw/` et JSONL sous `data/lakehouse/`; Delta Lake et ADLS Gen2 sont la cible, pas le stockage actuel. |
| Serving | Fournir des requetes de sante, evenements, cours et recherche aux consommateurs. | FastAPI lit les tables JSONL locales. PostgreSQL, OpenSearch et Power BI/dashboard ne sont pas encore integres au chemin executable. |
| Transverse | Rendre le systeme reproductible, observable, configurable et deployable sans exposer de secrets. | Docker Compose, tests et configuration d'environnement; Azure Container Apps, Key Vault et Azure Monitor sont la cible de deploiement. |

## Flux de donnees

### A — Actualites

1. Scrapy collecte une source autorisee et produit des articles avec `event_id`, `content_hash`, URL et horodatages UTC.
2. Le pipeline d'ingestion verifie les champs requis, deduplique au sein du crawl et ecrit un JSON par article dans `data/raw/news/`.
3. Le pipeline local relit les fichiers, deduplique par `event_id`, valide les champs et enrichit le texte avec les entites/tickers, le sentiment et le type d'evenement.
4. Les resultats sont ecrits en Bronze (`news_raw.jsonl`) et Silver (`news.jsonl`). Le topic Kafka `news.raw` est le transport cible, mais n'est pas branche au spider actuellement.

### B — Marches

1. Le collecteur interroge le endpoint Yahoo Chart pour des bougies OHLCV journalieres et normalise ticker, horodatage UTC, prix, volume et source.
2. Les lignes valides sont sauvegardees de maniere stable dans `data/raw/market/`; une relance remplace le meme fichier pour la meme cle ticker/temps/source.
3. Le pipeline local valide les valeurs, deduplique par ticker/horodatage/source et ecrit `market_raw.jsonl` en Bronze et `market_prices.jsonl` en Silver.
4. Kafka `market.raw` puis un job Spark sont le chemin cible, non encore relies au collecteur local. La disponibilite et les conditions du fournisseur peuvent changer.

### C — Correlation

1. Le pipeline associe chaque article enrichi aux entites detectees et cherche les prix correspondants au ticker.
2. Il calcule les rendements disponibles sur les fenetres configurees apres publication et produit un score avec ses composantes.
3. Le resultat Gold `news_market_correlation.jsonl` conserve l'article, le ticker, les rendements et un avertissement explicite sur l'absence de preuve causale.
4. FastAPI expose les tables locales. L'indexation OpenSearch, les calculs Spark/Delta et un dashboard sont des evolutions planifiees.

## Stockage et idempotence

- Les entrees brutes sont conservees sous `data/raw/news/` et `data/raw/market/`; les sorties calculees sont sous `data/lakehouse/{bronze,silver,gold}/`.
- Le pipeline local reconstruit deterministement les fichiers derives depuis les entrees brutes. Les articles sont dedupliques par `event_id`; les prix par `(ticker, ts, source)`.
- Kafka offre une livraison at-least-once: un consommateur peut recevoir un message plusieurs fois. En cible, les ecritures Silver doivent donc etre idempotentes, par exemple avec un `MERGE` Delta sur une cle stable. Cette garantie Delta n'est pas encore implementee.
- Les messages invalides doivent etre envoyes a `processing.dlq` avec leur erreur; le branchement complet de validation/producteurs/consommateurs reste a faire.

## Mapping local vers Azure

| Local / composant actuel | Cible Azure | Etat |
|---|---|---|
| Kafka local, topics `news.raw` et `market.raw` | Azure Event Hubs avec endpoint Kafka | A configurer; le pipeline local n'utilise pas encore Kafka. |
| Jobs Spark | Azure Databricks | Cible; les jobs actuels ne sont pas finalises. |
| Fichiers locaux JSON/JSONL (cible Delta) | ADLS Gen2, chemins `abfss://...` | Migration a faire; le local actuel utilise des fichiers JSON/JSONL. |
| Variables d'environnement et `.env` local | Azure Key Vault pour les secrets | A configurer; ne jamais commiter de secrets. |
| Services conteneurises / Docker Compose local | Azure Container Apps | Cible de deploiement; Compose sert au developpement local. |
| Logs et metriques locaux | Azure Monitor | Cible; observabilite cloud a mettre en place. |
| FastAPI local | Azure Container Apps (API) | Deploiement non realise. |

## Limites et prochaines etapes

Le MVP executable est le parcours fichiers JSON -> pipeline Python local -> tables JSONL -> FastAPI. Les prochaines etapes sont de valider les schemas de bout en bout, brancher les producteurs et consommateurs Kafka avec DLQ, finaliser les jobs Spark/Delta avec ecritures idempotentes, puis ajouter recherche et deploiement cloud. Voir [README.md](../README.md), [ROADMAP.md](ROADMAP.md) et [Azure README](../infrastructure/azure/README.md) pour le statut et les etapes operationnelles.
