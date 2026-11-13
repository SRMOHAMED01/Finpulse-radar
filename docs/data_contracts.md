# Contrats de donnees

## Objectif
Definir exactement les champs de chaque evenement echange entre les couches.

## Ce que tu dois faire
1. Pour chaque topic, liste les champs, types et regles (obligatoire ou non).
2. Garde ce fichier synchronise avec `streaming/schemas/*.json`.
3. Regle : tous les timestamps doivent etre des dates-heures ISO 8601 valides en UTC, avec le suffixe `Z` (par exemple `2026-10-29T08:30:00Z`). Les dates invalides, les fuseaux manquants et les offsets non canoniques sont rejetes par le validateur.
4. Definis la cle de deduplication de chaque flux.

## Validation
Chaque champ des schemas JSON est documente ici avec un exemple.

## news.raw
| Champ | Type | Obligatoire | Exemple |
|---|---|---|---|
| event_id | string | oui | sha256(url normalisee) |
| source | string | oui | synthetic-demo |
| url | string | oui | https://example.test/article |
| title | string non vide | oui | Apple reports quarterly earnings |
| body | string ou null | non | Article body text |
| published_at | date-time ISO 8601 UTC, suffixe `Z` | oui | 2026-10-29T08:30:00Z |
| collected_at | date-time ISO 8601 UTC, suffixe `Z` | oui | 2026-10-29T08:31:12Z |
| content_hash | string | oui | sha256(title+body normalises) |
| language | string ou null | non | en |

Cle d'idempotence : `event_id` (URL normalisee, sans parametres utm).

## market.raw
| Champ | Type | Obligatoire | Exemple |
|---|---|---|---|
| ticker | string | oui | AAPL |
| ts | date-time ISO 8601 UTC, suffixe `Z` | oui | 2026-10-29T08:30:00Z |
| open/high/low/close | number > 0 | oui | 100.25 |
| volume | number >= 0 | oui | 1200000 |
| currency | string ou null | non | USD |
| source | string | oui | synthetic-demo |

Regles OHLCV : `high >= low`, prix strictement positifs, volume non negatif. Cle d'idempotence : `(ticker, ts, source)`.

Les tables Silver/Gold locales sont des JSONL. La table Silver `news.jsonl` ajoute les enrichissements `entities`, `sentiment` et `classification`. La table Gold `news_market_correlation.jsonl` inclut le rendement disponible sur `5m`, `1h`, et `1d`, `volume_zscore`, `volume_anomaly`, un score de pertinence, ses composantes, et l'avertissement de non-causalite.
