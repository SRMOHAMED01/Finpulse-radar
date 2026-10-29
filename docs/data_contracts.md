# Contrats de donnees

## Objectif
Definir exactement les champs de chaque evenement echange entre les couches.

## Ce que tu dois faire
1. Pour chaque topic, liste les champs, types et regles (obligatoire ou non).
2. Garde ce fichier synchronise avec `streaming/schemas/*.json`.
3. Regle : tous les timestamps en UTC ISO 8601 (`2026-10-29T08:30:00Z`).
4. Definis la cle de deduplication de chaque flux.

## Validation
Chaque champ des schemas JSON est documente ici avec un exemple.

## news.raw
| Champ | Type | Obligatoire | Exemple |
|---|---|---|---|
| event_id | string | oui | sha256(url) |
| source | string | oui | exemple-news |
| url | string | oui | https://... |
| title | string | oui | ... |
| body | string | non | ... |
| published_at | string UTC | oui | 2026-10-29T08:30:00Z |
| collected_at | string UTC | oui | 2026-10-29T08:31:12Z |
| content_hash | string | oui | sha256(title+body) |

## market.raw
TODO : meme tableau pour ticker, ts, open, high, low, close, volume, currency, source.
