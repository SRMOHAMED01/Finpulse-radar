# ADR 0002 - Lakehouse Delta Lake en architecture medaillon

## Objectif
Justifier Bronze / Silver / Gold.

## Ce que tu dois faire
1. Contexte : besoin de rejouer, auditer, recalculer.
2. Decision : Bronze brut, Silver nettoye, Gold metier.
3. Consequences : plus de stockage, mais traçabilite et reproductibilite.
4. Alternatives : PostgreSQL seul, fichiers Parquet simples.

## Validation
Le lien Gold -> Silver -> Bronze est explique avec un exemple concret.
