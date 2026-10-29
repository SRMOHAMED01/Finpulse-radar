# ADR 0001 - Kafka avec livraison at-least-once et ecriture idempotente

## Objectif
Expliquer pourquoi on accepte des doublons de livraison et comment on les neutralise.

## Ce que tu dois faire
1. Contexte : decris le risque de doublons (retry du producer, rejeu).
2. Decision : Kafka at-least-once + MERGE sur `event_id` dans Delta.
3. Consequences : ce qui est simple, ce qui reste a surveiller.
4. Alternatives rejetees : exactly-once de bout en bout (pourquoi pas).

## Validation
Tu peux expliquer cette decision a voix haute en 1 minute.

## Indices
- Question d'entretien classique : difference entre at-least-once, at-most-once, exactly-once.
